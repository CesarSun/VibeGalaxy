from __future__ import annotations

import json

from allauth.account.decorators import reauthentication_required
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse, HttpResponseBase
from django.shortcuts import redirect, render
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from apps.audit import services as audit
from apps.identity import services
from apps.identity.models import User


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
        {"has_mfa": services.has_mfa(user), "is_privileged": services.is_privileged(user)},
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
