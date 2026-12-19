"""Public API of the `identity` app.

Other apps must call only functions defined here (docs/04a-esquema-logico.md §1).
"""

from __future__ import annotations

import uuid
from typing import Any

from allauth.account.internal.flows.login import get_authentication_records
from allauth.account.models import EmailAddress
from allauth.usersessions.models import UserSession
from django.conf import settings
from django.contrib.auth.models import AbstractBaseUser, AnonymousUser
from django.db import transaction
from django.dispatch import Signal
from django.http import HttpRequest
from django.utils import timezone

from apps.audit import services as audit
from apps.identity.models import ROLE_GROUPS, BetaInvite, User

# Sent inside the deletion transaction so other apps (creators, catalog, engagement...) can
# apply their part of docs/04a-esquema-logico.md §6 without `identity` importing them.
account_deleting = Signal()  # kwargs: user_id


class AccountDeletionRefused(Exception):
    pass


def is_privileged(user: AbstractBaseUser | AnonymousUser) -> bool:
    """Staff, superusers and members of a role group (curator, moderator, admin)."""
    if not isinstance(user, User) or not user.is_authenticated:
        return False
    return user.is_staff or user.is_superuser or user.groups.filter(name__in=ROLE_GROUPS).exists()


def _authenticator_types(user: User) -> list[str]:
    if not settings.MFA_ENABLED:
        return []
    from allauth.mfa.models import Authenticator

    return sorted(Authenticator.objects.filter(user=user).values_list("type", flat=True))


def has_mfa(user: AbstractBaseUser | AnonymousUser) -> bool:
    if not isinstance(user, User) or not user.is_authenticated:
        return False
    return "totp" in _authenticator_types(user)


def session_used_mfa(request: HttpRequest) -> bool:
    """True when the current session's sign-in included a second factor."""
    records = get_authentication_records(request, request.user if request.user.is_authenticated else None)
    return any(record.get("method") == "mfa" for record in records)


def find_usable_invite(code: str) -> BetaInvite | None:
    if not code:
        return None
    invite = BetaInvite.objects.filter(code=code).first()
    return invite if invite is not None and invite.is_usable else None


def consume_invite(code: str, user: User) -> None:
    """Mark the invite as used by `user`. Raises if it is no longer usable (race-safe)."""
    with transaction.atomic():
        invite = BetaInvite.objects.select_for_update().get(code=code)
        if not invite.is_usable or invite.email != user.email:
            raise ValueError("invite is not usable for this account")
        invite.used_by = user
        invite.used_at = timezone.now()
        invite.save(update_fields=["used_by", "used_at"])
    audit.record("invite.used", target_type="beta_invite", target_id=invite.pk, actor_id=user.pk)


def export_account(user: User) -> dict[str, Any]:
    """Everything this app stores about the person (RF-ID-06). Secrets are never exported."""
    return {
        "format": "vibegalaxy-account-export/1",
        "exported_at": timezone.now().isoformat(),
        "account": {
            "id": user.pk,
            "email": user.email,
            "ui_language": user.ui_language,
            "level": user.level,
            "date_joined": user.date_joined.isoformat(),
            "last_login": user.last_login.isoformat() if user.last_login else None,
            "onboarded_at": user.onboarded_at.isoformat() if user.onboarded_at else None,
            "roles": sorted(user.groups.values_list("name", flat=True)),
        },
        "email_addresses": [
            {"email": address.email, "verified": address.verified, "primary": address.primary}
            for address in EmailAddress.objects.filter(user=user).order_by("pk")
        ],
        "second_factors": _authenticator_types(user),
        "sessions": [
            {
                "created_at": session.created_at.isoformat(),
                "last_seen_at": session.last_seen_at.isoformat(),
                "ip": session.ip,
                "user_agent": session.user_agent,
            }
            for session in UserSession.objects.filter(user=user).order_by("pk")
        ],
        "beta_invite_used": BetaInvite.objects.filter(used_by=user).exists(),
    }


def deletion_refusal(user: User) -> str | None:
    """Why this account cannot delete itself, or None (D-071).

    Role holders must lose their roles first; a super admin may delete itself unless it is
    the last active one (someone must always be able to administer the site).
    """
    if user.is_superuser:
        others = User.objects.filter(is_superuser=True, is_active=True).exclude(pk=user.pk)
        return None if others.exists() else "last_super_admin"
    if is_privileged(user):
        return "has_role"
    return None


def delete_account(user: User) -> None:
    """Anonymize the account in one transaction (docs/04a-esquema-logico.md §6, D-062).

    The row stays (ids referenced elsewhere remain valid) but nothing identifies the person
    and signing in becomes impossible. See `deletion_refusal` for who may not.
    """
    refusal = deletion_refusal(user)
    if refusal:
        raise AccountDeletionRefused(refusal)
    with transaction.atomic():
        account_deleting.send(sender=User, user_id=user.pk)
        for session in UserSession.objects.filter(user=user):
            session.end()
        EmailAddress.objects.filter(user=user).delete()
        if settings.MFA_ENABLED:
            from allauth.mfa.models import Authenticator

            Authenticator.objects.filter(user=user).delete()
        user.groups.clear()
        user.user_permissions.clear()
        user.email = f"deleted-{uuid.uuid4().hex}@deleted.invalid"
        user.set_unusable_password()
        user.is_active = False
        user.is_staff = False
        user.is_superuser = False
        user.anonymized_at = timezone.now()
        user.save()
        audit.record("account.deleted", target_type="user", target_id=user.pk, actor_id=user.pk)
