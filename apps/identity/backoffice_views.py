"""Administration area screens owned by `identity` (E-F3.6, D-075): overview, invites,
accounts, team and roles, activity log. Every view checks a capability; every change goes
through `services`, which enforces invariants and writes the audit log."""

from __future__ import annotations

from collections.abc import Callable
from datetime import timedelta
from functools import wraps
from typing import Any

from allauth.account.models import EmailAddress
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Count, Q, QuerySet
from django.http import HttpRequest, HttpResponse, HttpResponseBase
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone, translation
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from apps.audit import services as audit
from apps.audit.models import AuditLog
from apps.core import flags
from apps.core.backoffice import can, stats_for
from apps.identity import services
from apps.identity.models import ROLE_GROUPS, BetaInvite, Feedback, InviteRequest, Level, User
from apps.identity.services import AdminActionRefused

View = Callable[..., HttpResponseBase]

REFUSALS = {
    "self": gettext_lazy("You cannot do this to your own account."),
    "super_admin": gettext_lazy("Only a super admin can do this to a super admin."),
    "has_role": gettext_lazy("This account has a role. Remove its roles first (Team and roles)."),
    "last_super_admin": gettext_lazy("There must always be at least one super admin."),
    "limit": gettext_lazy("There can be at most two super admins."),
    "account_exists": gettext_lazy("This e-mail already has an account."),
    "invite_exists": gettext_lazy("This e-mail already has an open invite."),
    "not_open": gettext_lazy("This invite is no longer open."),
    "inactive": gettext_lazy("This account is suspended or deleted."),
    "deleted": gettext_lazy("This account was deleted and cannot be reactivated."),
}
REASON_LABELS = {
    "spam": gettext_lazy("Spam or misleading promotion"),
    "scam": gettext_lazy("Scam, malware or dangerous link"),
    "abuse": gettext_lazy("Offensive or abusive behavior"),
    "owner_request": gettext_lazy("The person asked for it"),
    "good_history": gettext_lazy("Good track record"),
    "suspicious_activity": gettext_lazy("Suspicious activity"),
    "manual_review": gettext_lazy("Manual review"),
    "other": gettext_lazy("Other reason under the code of conduct"),
}
ROLE_LABELS = {
    "admin": gettext_lazy("Administrator"),
    "moderator": gettext_lazy("Moderator"),
    "curator": gettext_lazy("Curator"),
}
ROLE_HELP = {
    "admin": gettext_lazy("Everything, except changing the activity log."),
    "moderator": gettext_lazy("Moderation queue, hide or remove content, suspend accounts, set levels."),
    "curator": gettext_lazy("Collections and highlights."),
}
INVITE_DAYS = (7, 14, 30)
FACES = {"bad": "😕", "ok": "🙂", "great": "😍"}
MOOD_LABELS = {"bad": gettext_lazy("Not good"), "ok": gettext_lazy("OK"), "great": gettext_lazy("Loved it")}
PER_PAGE = 50


def capability(name: str) -> Callable[[View], View]:
    def decorator(view: View) -> View:
        @wraps(view)
        def wrapper(request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponseBase:
            if not can(request.user, name):
                raise PermissionDenied
            return view(request, *args, **kwargs)

        return never_cache(login_required(wrapper))

    return decorator


def _actor(request: HttpRequest) -> User:
    if not isinstance(request.user, User):
        raise PermissionDenied
    return request.user


def _refused(request: HttpRequest, error: AdminActionRefused) -> None:
    messages.error(request, str(REFUSALS.get(error.code, _("This action is not allowed."))))


def _confirmed(request: HttpRequest) -> bool:
    if request.POST.get("confirm") == "yes":
        return True
    messages.error(request, _("Tick the box to confirm."))
    return False


def _choices(keys: tuple[str, ...]) -> list[tuple[str, Any]]:
    return [(key, REASON_LABELS[key]) for key in keys]


# --- Overview -----------------------------------------------------------------------------------


@capability("backoffice")
def overview(request: HttpRequest) -> HttpResponse:
    now = timezone.now()
    invites = BetaInvite.objects.all()
    stats = {
        "open_invites": sum(1 for invite in invites.filter(used_at=None, expires_at__gt=now)),
        "used_invites": invites.exclude(used_at=None).count(),
        "new_accounts": User.objects.filter(
            date_joined__gte=now - timedelta(days=7), anonymized_at=None
        ).count(),
        "active_accounts": User.objects.filter(is_active=True, anonymized_at=None).count(),
        "team": User.objects.filter(Q(is_superuser=True) | Q(groups__name__in=ROLE_GROUPS))
        .distinct()
        .count(),
    }
    recent = AuditLog.objects.order_by("-created_at")[:8] if can(request.user, "view_audit") else []
    return render(
        request,
        "backoffice/overview.html",
        {
            "active": "overview",
            "stats": stats,
            "more": stats_for(request.user),
            "recent": _with_actors(list(recent)),
        },
    )


# --- Invites ------------------------------------------------------------------------------------


@capability("manage_invites")
def invites(request: HttpRequest) -> HttpResponse:
    actor = _actor(request)
    if request.method == "POST":
        try:
            days = int(request.POST.get("days", "14"))
            language = request.POST.get("language", settings.LANGUAGE_CODE)
            if days not in INVITE_DAYS or language not in dict(settings.PUBLIC_LANGUAGES):
                raise AdminActionRefused("invalid")
            email = request.POST.get("email", "").strip()
            if "@" not in email:
                messages.error(request, _("Enter a valid e-mail address."))
            else:
                invite = services.create_invite(email, language=language, days=days, actor=actor)
                if request.POST.get("send_email") == "1":
                    services.email_invite(invite, actor=actor)
                    messages.success(request, _("Invite created and sent by e-mail."))
                else:
                    messages.success(request, _("Invite created. Copy the link and send it to the person."))
                return redirect(f"{reverse('backoffice:invites')}?new={invite.pk}")
        except AdminActionRefused as error:
            _refused(request, error)
        except ValueError:
            messages.error(request, _("This action is not allowed."))
    now = timezone.now()
    status = request.GET.get("status", "open")
    queryset: QuerySet[BetaInvite] = BetaInvite.objects.order_by("-created_at")
    filters = {
        "open": queryset.filter(used_at=None, expires_at__gt=now),
        "used": queryset.exclude(used_at=None),
        "expired": queryset.filter(used_at=None, expires_at__lte=now),
        "all": queryset,
    }
    rows = filters.get(status, filters["open"])[:200]
    return render(
        request,
        "backoffice/invites.html",
        {
            "active": "invites",
            "status": status if status in filters else "open",
            "counts": {key: value.count() for key, value in filters.items()},
            "invites": [(invite, _invite_link(request, invite)) for invite in rows],
            "new_id": request.GET.get("new", ""),
            "languages": settings.PUBLIC_LANGUAGES,
            "days": INVITE_DAYS,
        },
    )


def _invite_link(request: HttpRequest, invite: BetaInvite) -> str:
    with translation.override(invite.language):
        path = reverse("account_signup")
    return request.build_absolute_uri(f"{path}?invite={invite.code}")


@capability("manage_invites")
@require_POST
def invite_email(request: HttpRequest, pk: int) -> HttpResponseBase:
    try:
        services.email_invite(get_object_or_404(BetaInvite, pk=pk), actor=_actor(request))
        messages.success(request, _("Invite sent by e-mail."))
    except AdminActionRefused as error:
        _refused(request, error)
    return redirect(f"{reverse('backoffice:invites')}?new={pk}")


@capability("manage_invites")
@require_POST
def invite_cancel(request: HttpRequest, pk: int) -> HttpResponseBase:
    try:
        services.cancel_invite(get_object_or_404(BetaInvite, pk=pk), actor=_actor(request))
        messages.success(request, _("Invite cancelled."))
    except AdminActionRefused as error:
        _refused(request, error)
    return redirect("backoffice:invites")


# --- Accounts -----------------------------------------------------------------------------------


@capability("manage_invites")
def invite_requests(request: HttpRequest) -> HttpResponse:
    """People who asked for an invite (E-F4.7 part 2, D-091): oldest first, accept or refuse."""
    status = request.GET.get("status", "waiting")
    queryset: QuerySet[InviteRequest] = InviteRequest.objects.select_related("decided_by")
    filters = {
        "waiting": queryset.filter(status=InviteRequest.Status.WAITING).order_by("created_at"),
        "accepted": queryset.filter(status=InviteRequest.Status.ACCEPTED).order_by("-decided_at"),
        "refused": queryset.filter(status=InviteRequest.Status.REFUSED).order_by("-decided_at"),
    }
    status = status if status in filters else "waiting"
    return render(
        request,
        "backoffice/invite_requests.html",
        {
            "active": "invite_requests",
            "status": status,
            "counts": {key: value.count() for key, value in filters.items()},
            "rows": filters[status][: PER_PAGE * 4],
            "kept_days": services.REFUSED_KEPT_DAYS,
            "invite_days": services.REQUEST_INVITE_DAYS,
        },
    )


@capability("manage_invites")
@require_POST
def invite_request_decide(request: HttpRequest, pk: int) -> HttpResponseBase:
    item = get_object_or_404(InviteRequest, pk=pk)
    actor = _actor(request)
    try:
        if request.POST.get("decision") == "accept":
            services.accept_invite_request(item, actor=actor)
            messages.success(request, _("Invite sent by e-mail to %(email)s.") % {"email": item.email})
        else:
            services.refuse_invite_request(item, actor=actor)
            messages.success(request, _("Request refused."))
    except AdminActionRefused as error:
        _refused(request, error)
    return redirect("backoffice:invite_requests")


@capability("backoffice")
def feedback_inbox(request: HttpRequest) -> HttpResponse:
    """Opinions sent with the "Feedback" button (E-F4.7, D-091), newest first."""
    status = request.GET.get("status", "new")
    mood = request.GET.get("mood", "")
    queryset: QuerySet[Feedback] = Feedback.objects.select_related("user").order_by("-created_at")
    filters = {
        "new": queryset.filter(status=Feedback.Status.NEW),
        "read": queryset.filter(status=Feedback.Status.READ),
        "all": queryset,
    }
    status = status if status in filters else "new"
    rows = filters[status]
    if mood in Feedback.Mood.values:
        rows = rows.filter(mood=mood)
    moods = {row["mood"]: row["n"] for row in queryset.values("mood").annotate(n=Count("pk"))}
    return render(
        request,
        "backoffice/feedback.html",
        {
            "active": "feedback",
            "status": status,
            "mood": mood,
            "counts": {key: value.count() for key, value in filters.items()},
            "moods": [(value, FACES[value], MOOD_LABELS[value], moods.get(value, 0)) for value in FACES],
            "rows": [(row, f"{FACES[row.mood]} {MOOD_LABELS[row.mood]}") for row in rows[: PER_PAGE * 4]],
        },
    )


@capability("backoffice")
@require_POST
def feedback_mark(request: HttpRequest, pk: int) -> HttpResponseBase:
    services.mark_feedback(get_object_or_404(Feedback, pk=pk), read=request.POST.get("read") == "1")
    return redirect(f"{reverse('backoffice:feedback')}?status={request.POST.get('back', 'new')}")


def _account_queryset(request: HttpRequest) -> tuple[QuerySet[User], str, str]:
    query = request.GET.get("q", "").strip()
    show = request.GET.get("show", "all")
    users = User.objects.filter(anonymized_at=None).order_by("-date_joined")
    if query:
        number = query.lstrip("#")
        users = users.filter(Q(email__icontains=query) | (Q(pk=int(number)) if number.isdigit() else Q()))
    if show == "new":
        users = users.filter(date_joined__gte=timezone.now() - timedelta(days=7))
    elif show == "team":
        users = users.filter(Q(is_superuser=True) | Q(groups__name__in=ROLE_GROUPS)).distinct()
    elif show == "suspended":
        users = users.filter(is_active=False)
    else:
        show = "all"
    return users, query, show


@capability("view_accounts")
def accounts(request: HttpRequest, pk: int | None = None) -> HttpResponse:
    users, query, show = _account_queryset(request)
    page = Paginator(users, PER_PAGE).get_page(request.GET.get("page"))
    selected = get_object_or_404(User, pk=pk) if pk is not None else None
    context: dict[str, Any] = {
        "active": "accounts",
        "page": page,
        "query": query,
        "show": show,
        "selected": selected,
        "querystring": request.GET.urlencode(),
    }
    if selected is not None:
        from apps.identity.roles import role_names

        context.update(
            {
                "roles": sorted(role_names(selected)),
                "emails": EmailAddress.objects.filter(user=selected).order_by("pk"),
                "levels": Level.choices,
                "level_reasons": _choices(services.LEVEL_REASONS),
                "suspension_reasons": _choices(services.SUSPENSION_REASONS),
                "deletion_reasons": _choices(services.DELETION_REASONS),
                "history": _with_actors(
                    list(
                        AuditLog.objects.filter(target_type="user", target_id=str(selected.pk)).order_by(
                            "-created_at"
                        )[:20]
                    )
                )
                if can(request.user, "view_audit")
                else None,
            }
        )
    return render(request, "backoffice/accounts.html", context)


def _back_to_account(request: HttpRequest, pk: int) -> HttpResponseBase:
    url = reverse("backoffice:account", args=[pk])
    querystring = request.POST.get("querystring", "")
    return redirect(f"{url}?{querystring}" if querystring else url)


@capability("set_level")
@require_POST
def account_level(request: HttpRequest, pk: int) -> HttpResponseBase:
    try:
        services.set_level(
            get_object_or_404(User, pk=pk),
            request.POST.get("level", ""),
            request.POST.get("reason", ""),
            actor=_actor(request),
        )
        messages.success(request, _("Level changed."))
    except AdminActionRefused as error:
        _refused(request, error)
    return _back_to_account(request, pk)


@capability("suspend_accounts")
@require_POST
def account_suspend(request: HttpRequest, pk: int) -> HttpResponseBase:
    if _confirmed(request):
        try:
            services.suspend_account(
                get_object_or_404(User, pk=pk), request.POST.get("reason", ""), actor=_actor(request)
            )
            messages.success(request, _("Account suspended and signed out everywhere."))
        except AdminActionRefused as error:
            _refused(request, error)
    return _back_to_account(request, pk)


@capability("suspend_accounts")
@require_POST
def account_reactivate(request: HttpRequest, pk: int) -> HttpResponseBase:
    try:
        services.reactivate_account(get_object_or_404(User, pk=pk), actor=_actor(request))
        messages.success(request, _("Account reactivated."))
    except AdminActionRefused as error:
        _refused(request, error)
    return _back_to_account(request, pk)


@capability("suspend_accounts")
@require_POST
def account_sessions(request: HttpRequest, pk: int) -> HttpResponseBase:
    try:
        count = services.end_sessions(get_object_or_404(User, pk=pk), actor=_actor(request))
        messages.success(request, _("%(count)s session(s) ended.") % {"count": count})
    except AdminActionRefused as error:
        _refused(request, error)
    return _back_to_account(request, pk)


@capability("delete_accounts")
@require_POST
def account_delete(request: HttpRequest, pk: int) -> HttpResponseBase:
    if _confirmed(request):
        try:
            services.admin_delete_account(
                get_object_or_404(User, pk=pk), request.POST.get("reason", ""), actor=_actor(request)
            )
            messages.success(request, _("Account deleted (anonymized)."))
            return redirect("backoffice:accounts")
        except AdminActionRefused as error:
            _refused(request, error)
    return _back_to_account(request, pk)


# --- Team and roles -----------------------------------------------------------------------------


@capability("backoffice")
def team(request: HttpRequest) -> HttpResponse:
    groups = []
    for role in ("admin", "moderator", "curator"):
        members = User.objects.filter(groups__name=role, anonymized_at=None).order_by("email")
        groups.append({"key": role, "label": ROLE_LABELS[role], "help": ROLE_HELP[role], "members": members})
    return render(
        request,
        "backoffice/team.html",
        {
            "active": "team",
            "super_admins": User.objects.filter(is_superuser=True, anonymized_at=None).order_by("email"),
            "groups": groups,
        },
    )


def _find_account(value: str) -> User | None:
    value = value.strip()
    number = value.lstrip("#")
    if number.isdigit():
        return User.objects.filter(pk=int(number), anonymized_at=None).first()
    return User.objects.filter(email__iexact=value, anonymized_at=None).first()


@capability("manage_roles")
@require_POST
def team_add(request: HttpRequest) -> HttpResponseBase:
    target = _find_account(request.POST.get("account", ""))
    role = request.POST.get("role", "")
    if target is None:
        messages.error(request, _("No account found with this e-mail or number."))
        return redirect("backoffice:team")
    try:
        if role == "super_admin":
            if not can(request.user, "manage_super_admins"):
                raise PermissionDenied
            if _confirmed(request):
                services.set_super_admin(target, True, actor=_actor(request))
                messages.success(request, _("Role given."))
        else:
            services.grant_role(target, role, actor=_actor(request))
            messages.success(request, _("Role given."))
    except AdminActionRefused as error:
        _refused(request, error)
    return redirect("backoffice:team")


@capability("manage_roles")
@require_POST
def team_remove(request: HttpRequest, pk: int, role: str) -> HttpResponseBase:
    target = get_object_or_404(User, pk=pk)
    try:
        if role == "super_admin":
            if not can(request.user, "manage_super_admins"):
                raise PermissionDenied
            services.set_super_admin(target, False, actor=_actor(request))
        else:
            services.revoke_role(target, role, actor=_actor(request))
        messages.success(request, _("Role removed."))
    except AdminActionRefused as error:
        _refused(request, error)
    return redirect("backoffice:team")


# --- Feature switches (E-F3.5) -----------------------------------------------------------------


@capability("manage_flags")
def feature_flags(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        key = request.POST.get("key", "")
        if key not in {flag.key for flag in flags.registered()}:
            raise PermissionDenied
        if _confirmed(request):
            services.set_flag(key, request.POST.get("enabled") == "1", actor=_actor(request))
            messages.success(request, _("Switch updated. It may take up to 30 seconds everywhere."))
        return redirect("backoffice:flags")
    rows = [
        {
            "flag": flag,
            "on": flags.is_enabled(flag.key),
            "default": flag.default_value(),
            "changed": flags.is_overridden(flag.key),
        }
        for flag in flags.registered()
    ]
    return render(request, "backoffice/flags.html", {"active": "flags", "rows": rows})


# --- Activity log -------------------------------------------------------------------------------

AUDIT_GROUPS = {
    "accounts": ("account.", "user.suspended", "user.reactivated", "user.level_set", "user.sessions_ended"),
    "roles": ("user.roles_", "user.super_admin_", "user.access_changed"),
    "invites": ("invite.",),
    "log": ("audit.",),
}
AUDIT_PERIODS = {"day": 1, "week": 7, "month": 30}


def _with_actors(entries: list[AuditLog]) -> list[dict[str, Any]]:
    ids = {entry.actor_id for entry in entries if entry.actor_id}
    emails = dict(User.objects.filter(pk__in=ids).values_list("pk", "email"))
    return [
        {"entry": entry, "actor": emails.get(entry.actor_id, "") if entry.actor_id else ""}
        for entry in entries
    ]


@capability("view_audit")
def audit_log(request: HttpRequest) -> HttpResponseBase:
    if request.method == "POST":
        if not can(request.user, "edit_audit"):
            raise PermissionDenied
        ids = [int(value) for value in request.POST.getlist("entry") if value.isdigit()]
        if ids and _confirmed(request):
            deleted = audit.super_admin_delete(ids, actor_id=_actor(request).pk)
            messages.success(
                request, _("%(count)s entries deleted. A new entry records this.") % {"count": deleted}
            )
        return redirect(f"{reverse('backoffice:audit')}?{request.POST.get('querystring', '')}")
    group = request.GET.get("group", "all")
    period = request.GET.get("period", "all")
    entries = AuditLog.objects.order_by("-created_at")
    if group in AUDIT_GROUPS:
        condition = Q()
        for prefix in AUDIT_GROUPS[group]:
            condition |= Q(action__startswith=prefix)
        entries = entries.filter(condition)
    else:
        group = "all"
    if group == "all" and request.GET.get("system") == "1":
        entries = entries.filter(actor_id=None)
    if period in AUDIT_PERIODS:
        entries = entries.filter(created_at__gte=timezone.now() - timedelta(days=AUDIT_PERIODS[period]))
    else:
        period = "all"
    target = request.GET.get("target", "").strip().lstrip("#")
    if target:
        entries = entries.filter(target_id=target)
    page = Paginator(entries, PER_PAGE).get_page(request.GET.get("page"))
    return render(
        request,
        "backoffice/audit.html",
        {
            "active": "audit",
            "page": page,
            "rows": _with_actors(list(page.object_list)),
            "group": group,
            "period": period,
            "target": target,
            "querystring": request.GET.urlencode(),
        },
    )
