"""Who may do what in the administration area (RF-ID-05, D-071, D-075).

Super admin (`is_superuser`) has every capability. The other roles are the groups in
ROLE_GROUPS. Kept in one table so permissions are easy to read and test.
"""

from __future__ import annotations

from typing import Any

from django.utils.translation import gettext_lazy as _

from apps.core import backoffice

ROLE_CAPABILITIES: dict[str, frozenset[str]] = {
    "admin": frozenset(
        {
            "backoffice",
            "manage_invites",
            "view_accounts",
            "suspend_accounts",
            "set_level",
            "delete_accounts",
            "manage_roles",
            "manage_flags",
            "view_audit",
            "moderate",
            "curate",
        }
    ),
    "moderator": frozenset({"backoffice", "view_accounts", "suspend_accounts", "set_level", "moderate"}),
    "curator": frozenset({"backoffice", "curate"}),
}
SUPER_ADMIN_ONLY = frozenset({"manage_super_admins", "edit_audit"})
MAX_SUPER_ADMINS = 2  # the owner and at most one more (D-071)


def role_names(user: Any) -> frozenset[str]:
    """Role groups of `user`, cached on the user object for the request."""
    cached: frozenset[str] | None = getattr(user, "_vg_roles", None)
    if cached is None:
        cached = frozenset(user.groups.filter(name__in=ROLE_CAPABILITIES).values_list("name", flat=True))
        user._vg_roles = cached
    return cached


def has_capability(user: Any, capability: str) -> bool:
    if not user.is_active:
        return False
    if user.is_superuser:
        return True
    if capability in SUPER_ADMIN_ONLY:
        return False
    return any(capability in ROLE_CAPABILITIES[role] for role in role_names(user))


def _new_feedback() -> int:
    from apps.identity.models import Feedback

    return int(Feedback.objects.filter(status=Feedback.Status.NEW).count())


def _waiting_requests() -> int:
    from apps.identity.models import InviteRequest

    return int(InviteRequest.objects.filter(status=InviteRequest.Status.WAITING).count())


def install() -> None:
    """Called from IdentityConfig.ready()."""
    backoffice.install_checker(has_capability)
    for section in (
        backoffice.Section("overview", _("Overview"), 10, "backoffice", "backoffice:overview"),
        backoffice.Section("invites", _("Invites"), 20, "manage_invites", "backoffice:invites"),
        backoffice.Section(
            "invite_requests",
            _("Invite requests"),
            21,
            "manage_invites",
            "backoffice:invite_requests",
            pending=_waiting_requests,
        ),
        backoffice.Section("accounts", _("Accounts"), 30, "view_accounts", "backoffice:accounts"),
        backoffice.Section(
            "feedback", _("Feedback"), 32, "backoffice", "backoffice:feedback", pending=_new_feedback
        ),
        backoffice.Section("team", _("Team and roles"), 40, "backoffice", "backoffice:team"),
        backoffice.Section("flags", _("Feature switches"), 45, "manage_flags", "backoffice:flags"),
        backoffice.Section("audit", _("Activity log"), 50, "view_audit", "backoffice:audit"),
    ):
        backoffice.register(section)
