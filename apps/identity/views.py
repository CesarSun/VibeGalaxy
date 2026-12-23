from __future__ import annotations

import hashlib
import json

from allauth.account.decorators import reauthentication_required
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.http import HttpRequest, HttpResponse, HttpResponseBase, JsonResponse
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import get_language
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from apps.audit import services as audit
from apps.core import legal
from apps.identity import services
from apps.identity.models import FEEDBACK_TEXT_MAX, Feedback, User


def _user(request: HttpRequest) -> User:
    if not isinstance(request.user, User):
        raise TypeError("signed-in user expected")
    return request.user


@never_cache
@login_required
def account_home(request: HttpRequest) -> HttpResponse:
    user = _user(request)
    return render(
        request,
        "identity/account.html",
        {
            "has_mfa": services.has_mfa(user),
            "is_privileged": services.is_privileged(user),
            "needs_terms": services.needs_terms(user),
            "terms_day": legal.VERSION,
            "nav": "perfil",
        },
    )


@never_cache
@login_required
@require_http_methods(["POST"])
def accept_terms(request: HttpRequest) -> HttpResponse:
    """The banner on the Profile when the terms changed (D-091)."""
    services.note_terms_accepted(_user(request))
    messages.success(request, _("Thank you. You accepted the new terms."))
    return redirect("identity:account")


def _visitor_key(request: HttpRequest) -> str:
    """Who is sending, for the hourly limit only: kept in the cache for an hour, never stored."""
    if request.user.is_authenticated:
        return f"u{request.user.pk}"
    raw = f"{settings.SECRET_KEY}:{request.META.get('REMOTE_ADDR', '')}".encode()
    return "v" + hashlib.sha256(raw).hexdigest()[:24]


def _safe_path(request: HttpRequest, value: str) -> str:
    value = value.strip()
    if value.startswith("/") and url_has_allowed_host_and_scheme(value, allowed_hosts={request.get_host()}):
        return value
    return ""


PLANS_MAX = 200


@never_cache
@require_http_methods(["GET", "POST"])
def request_invite(request: HttpRequest) -> HttpResponseBase:
    """Closed beta: people without an invite leave their e-mail (E-F4.7 part 2, D-091).
    The same page is shown where signing up is closed."""
    if request.user.is_authenticated:
        return redirect("identity:account")
    values = {"email": request.POST.get("email", "").strip(), "plans": request.POST.get("plans", "")}
    errors: dict[str, str] = {}
    sent = False
    if request.method == "POST":
        try:
            validate_email(values["email"])
        except ValidationError:
            errors["email"] = _("Enter a valid e-mail address.")
        if len(values["plans"].strip()) > PLANS_MAX:
            errors["plans"] = _("Use at most 200 characters.")
        if request.POST.get("website"):  # honeypot
            sent = True
        elif not errors and not services.allow_invite_request(_visitor_key(request)):
            errors["form"] = _("Too many requests in a short time. Try again later.")
        elif not errors:
            services.request_invite(
                values["email"], values["plans"], language=get_language() or settings.LANGUAGE_CODE
            )
            sent = True
    context = {"values": values, "errors": errors, "sent": sent, "plans_max": PLANS_MAX}
    return render(request, "identity/request_invite.html", context, status=400 if errors else 200)


@never_cache
@require_http_methods(["GET", "POST"])
def feedback(request: HttpRequest) -> HttpResponseBase:
    """The "Feedback" button (E-F4.7, D-091). The corner dialog sends here with fetch; this page
    is also the way without JavaScript. Visitors may send too, with an optional e-mail."""
    by_fetch = request.headers.get("X-Requested-With") == "fetch"
    values = {
        "mood": request.POST.get("mood", ""),
        "text": request.POST.get("text", ""),
        "email": request.POST.get("email", ""),
        "path": _safe_path(request, request.POST.get("path") or request.GET.get("from", "")),
    }
    error = ""
    sent = False
    if request.method == "POST":
        user = request.user if isinstance(request.user, User) else None
        if request.POST.get("website"):  # honeypot: people never see this field
            sent = True
        elif values["mood"] not in Feedback.Mood.values:
            error = _("Choose how it is going.")
        elif len(values["text"].strip()) > FEEDBACK_TEXT_MAX:
            error = _("Use at most 1,000 characters.")
        elif not services.allow_feedback(_visitor_key(request)):
            error = _("You sent many opinions in a short time. Try again later.")
        else:
            services.send_feedback(
                mood=values["mood"],
                text=values["text"],
                path=values["path"],
                language=get_language() or settings.LANGUAGE_CODE,
                user=user,
                email=values["email"] if "@" in values["email"] else "",
            )
            sent = True
        if by_fetch:
            if sent:
                return JsonResponse({"ok": True, "message": _("Thank you! The team reads every opinion.")})
            return JsonResponse({"ok": False, "message": error}, status=400)
    context = {
        "values": values,
        "error": error,
        "sent": sent,
        "text_max": FEEDBACK_TEXT_MAX,
    }
    return render(request, "identity/feedback.html", context, status=400 if error else 200)


@never_cache
@login_required
def account_settings(request: HttpRequest) -> HttpResponse:
    """Account settings, one card per subject (D-090); opened by the gear on the Profile tab."""
    user = _user(request)
    return render(
        request,
        "identity/settings.html",
        {
            "has_mfa": services.has_mfa(user),
            "is_privileged": services.is_privileged(user),
            "sessions": services.session_count(user),
            "nav": "perfil",
        },
    )


@never_cache
@login_required
@reauthentication_required
@require_http_methods(["GET", "POST"])
def account_export(request: HttpRequest) -> HttpResponseBase:
    """RF-ID-06: download everything we store about the account, as JSON."""
    if request.method == "GET":
        return render(request, "identity/export.html")
    user = _user(request)
    payload = json.dumps(services.export_account(user), ensure_ascii=False, indent=2)
    audit.record("account.exported", target_type="user", target_id=user.pk, actor_id=user.pk)
    response = HttpResponse(payload, content_type="application/json; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="vibegalaxy-account.json"'
    return response


@never_cache
@login_required
@reauthentication_required
@require_http_methods(["GET", "POST"])
def account_delete(request: HttpRequest) -> HttpResponseBase:
    """RF-ID-06 / D-062: anonymize the account after explicit confirmation."""
    user = _user(request)
    refused = services.deletion_refusal(user)
    if request.method == "POST" and not refused:
        if request.POST.get("confirm") != "yes":
            messages.error(request, _("Tick the box to confirm."))
            return redirect("identity:delete")
        services.delete_account(user)
        logout(request)
        return render(request, "identity/deleted.html")
    return render(request, "identity/delete.html", {"refused": refused})
