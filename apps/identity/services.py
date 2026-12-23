"""Public API of the `identity` app.

Other apps must call only functions defined here (docs/04a-esquema-logico.md §1).
"""

from __future__ import annotations

import uuid
from datetime import timedelta
from typing import Any

from allauth.account.internal.flows.login import get_authentication_records
from allauth.account.models import EmailAddress
from allauth.usersessions.models import UserSession
from django.conf import settings
from django.contrib.auth.models import AbstractBaseUser, AnonymousUser
from django.core.cache import cache
from django.db import transaction
from django.dispatch import Signal
from django.http import HttpRequest
from django.utils import timezone

from apps.audit import services as audit
from apps.core import legal
from apps.identity.models import FEEDBACK_TEXT_MAX, ROLE_GROUPS, BetaInvite, Feedback, InviteRequest, User

# Sent inside the deletion transaction so other apps (creators, catalog, engagement...) can
# apply their part of docs/04a-esquema-logico.md §6 without `identity` importing them.
account_deleting = Signal()  # kwargs: user_id
# Sent by `export_account`; each receiver returns a dict of its own top-level sections (RF-ID-06).
account_exporting = Signal()  # kwargs: user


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
    """Everything stored about the person (RF-ID-06). Secrets are never exported."""
    data: dict[str, Any] = {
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
            "terms_version": user.terms_version.isoformat() if user.terms_version else None,
            "terms_accepted_at": user.terms_accepted_at.isoformat() if user.terms_accepted_at else None,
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
        "feedback": [
            {"mood": f.mood, "text": f.text, "page": f.path, "sent_at": f.created_at.isoformat()}
            for f in Feedback.objects.filter(user=user).order_by("pk")
        ],
    }
    for _receiver, part in account_exporting.send(sender=User, user=user):
        if isinstance(part, dict):
            data.update(part)
    return data


def session_count(user: User) -> int:
    return int(UserSession.objects.filter(user=user).count())


def mark_onboarded(user: User) -> None:
    """The person went through the welcome step (finished or skipped it)."""
    if user.onboarded_at is None:
        user.onboarded_at = timezone.now()
        user.save(update_fields=["onboarded_at"])


# --- Terms and feedback (E-F4.7, D-091) ---------------------------------------------------------

FEEDBACK_PER_HOUR = 10


def note_terms_accepted(user: User, *, save: bool = True) -> None:
    """The person accepted the current terms and privacy policy."""
    user.terms_version = legal.VERSION
    user.terms_accepted_at = timezone.now()
    if save:
        user.save(update_fields=["terms_version", "terms_accepted_at"])


def needs_terms(user: User) -> bool:
    """True when the terms changed since the person last accepted them (or never did)."""
    return user.terms_version is None or user.terms_version < legal.VERSION


INVITE_REQUESTS_PER_HOUR = 5


def _allow(kind: str, key: str, per_hour: int) -> bool:
    cache_key = f"identity:{kind}:{key}"
    cache.add(cache_key, 0, 3600)
    try:
        return int(cache.incr(cache_key)) <= per_hour
    except ValueError:  # expired between the two calls
        return True


def allow_feedback(key: str) -> bool:
    """A limit per person (or per browser for visitors) keeps the inbox from being flooded."""
    return _allow("feedback", key, FEEDBACK_PER_HOUR)


def allow_invite_request(key: str) -> bool:
    return _allow("invite_request", key, INVITE_REQUESTS_PER_HOUR)


def send_feedback(
    *, mood: str, text: str, path: str, language: str, user: User | None, email: str = ""
) -> Feedback:
    if mood not in Feedback.Mood.values:
        raise ValueError("mood")
    return Feedback.objects.create(
        mood=mood,
        text=text.strip()[:FEEDBACK_TEXT_MAX],
        path=path.split("?", 1)[0][:300],
        language=language[:10],
        user=user,
        email="" if user is not None else email.strip().lower()[:254],
    )


def mark_feedback(feedback: Feedback, *, read: bool) -> None:
    feedback.status = Feedback.Status.READ if read else Feedback.Status.NEW
    feedback.save(update_fields=["status"])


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
    """The person deletes their own account (RF-ID-06)."""
    _anonymize(user, actor_id=user.pk, reason="self")


def _anonymize(user: User, *, actor_id: int, reason: str) -> None:
    """Anonymize the account in one transaction (docs/04a-esquema-logico.md §6, D-062).

    The row stays (ids referenced elsewhere remain valid) but nothing identifies the person
    and signing in becomes impossible. See `deletion_refusal` for who may not.
    """
    refusal = deletion_refusal(user) if reason == "self" else None
    if refusal:
        raise AccountDeletionRefused(refusal)
    with transaction.atomic():
        account_deleting.send(sender=User, user_id=user.pk)
        for session in UserSession.objects.filter(user=user):
            session.end()
        EmailAddress.objects.filter(user=user).delete()
        Feedback.objects.filter(user=user).update(user=None, email="")
        InviteRequest.objects.filter(email=user.email.lower()).delete()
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
        user._vg_audited = True  # type: ignore[attr-defined]
        user.save()
        audit.record(
            "account.deleted",
            target_type="user",
            target_id=user.pk,
            actor_id=actor_id,
            data={"reason": reason},
        )


# --- Administration area (E-F3.6, D-075) ---------------------------------------------------------
# Views check capabilities (apps/core/backoffice.py); these functions enforce the invariants
# that hold whoever calls them, and record each action with a reason code.

SUSPENSION_REASONS = ("spam", "scam", "abuse", "owner_request", "other")
LEVEL_REASONS = ("good_history", "suspicious_activity", "manual_review", "other")
DELETION_REASONS = ("owner_request", "spam", "scam", "abuse", "other")


class AdminActionRefused(Exception):
    """`code` explains why: self, super_admin, has_role, last_super_admin, limit, exists, ..."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def _check_target(actor: User, target: User) -> None:
    from apps.identity.roles import has_capability, role_names

    if actor.pk == target.pk:
        raise AdminActionRefused("self")
    if target.is_superuser and not actor.is_superuser:
        raise AdminActionRefused("super_admin")
    if role_names(target) and not has_capability(actor, "manage_roles"):
        raise AdminActionRefused("has_role")


def _reason(value: str, allowed: tuple[str, ...]) -> str:
    if value not in allowed:
        raise AdminActionRefused("reason")
    return value


def create_invite(email: str, *, language: str, days: int, actor: User) -> BetaInvite:
    email = email.strip().lower()
    if User.objects.filter(email__iexact=email).exists():
        raise AdminActionRefused("account_exists")
    if any(invite.is_usable for invite in BetaInvite.objects.filter(email=email)):
        raise AdminActionRefused("invite_exists")
    invite = BetaInvite.objects.create(
        email=email,
        language=language,
        invited_by=actor,
        expires_at=timezone.now() + timedelta(days=days),
    )
    audit.record("invite.created", target_type="beta_invite", target_id=invite.pk, actor_id=actor.pk)
    return invite


def email_invite(invite: BetaInvite, *, actor: User) -> None:
    """Queue the invite e-mail in the invite's language (E-F3.5). The outbox keeps only the id."""
    from apps.notifications import services as notifications

    if not invite.is_usable:
        raise AdminActionRefused("not_open")
    notifications.send_email("identity/invite", invite.email, invite.language, {"invite_id": invite.pk})
    audit.record("invite.emailed", target_type="beta_invite", target_id=invite.pk, actor_id=actor.pk)


# --- Invite requests (E-F4.7 part 2, D-091) ------------------------------------------------------

REQUEST_INVITE_DAYS = 14
REFUSED_KEPT_DAYS = 90


def request_invite(email: str, plans: str, *, language: str) -> InviteRequest | None:
    """Someone without an invite asks for one. Returns None when nothing new is needed (account,
    open invite or a waiting request for the e-mail); the page says the same either way, so it
    never tells whether an e-mail has an account."""
    email = email.strip().lower()
    if User.objects.filter(email__iexact=email).exists():
        return None
    if any(invite.is_usable for invite in BetaInvite.objects.filter(email=email)):
        return None
    if InviteRequest.objects.filter(email=email, status=InviteRequest.Status.WAITING).exists():
        return None
    return InviteRequest.objects.create(email=email, plans=plans.strip()[:200], language=language[:10])


def accept_invite_request(item: InviteRequest, *, actor: User) -> BetaInvite:
    """Creates the invite and sends it by e-mail, in the language the person asked in."""
    if item.status != InviteRequest.Status.WAITING:
        raise AdminActionRefused("not_open")
    with transaction.atomic():
        invite = create_invite(item.email, language=item.language, days=REQUEST_INVITE_DAYS, actor=actor)
        item.status = InviteRequest.Status.ACCEPTED
        item.decided_at = timezone.now()
        item.decided_by = actor
        item.invite = invite
        item.save(update_fields=["status", "decided_at", "decided_by", "invite"])
        email_invite(invite, actor=actor)
    return invite


def refuse_invite_request(item: InviteRequest, *, actor: User) -> None:
    if item.status != InviteRequest.Status.WAITING:
        raise AdminActionRefused("not_open")
    item.status = InviteRequest.Status.REFUSED
    item.decided_at = timezone.now()
    item.decided_by = actor
    item.save(update_fields=["status", "decided_at", "decided_by"])
    audit.record("invite_request.refused", target_type="invite_request", target_id=item.pk, actor_id=actor.pk)


def erase_refused_requests(days: int = REFUSED_KEPT_DAYS) -> int:
    """Refused requests (with their e-mail) are deleted 90 days after the answer (D-091)."""
    limit = timezone.now() - timedelta(days=days)
    deleted, _rows = InviteRequest.objects.filter(
        status=InviteRequest.Status.REFUSED, decided_at__lt=limit
    ).delete()
    return int(deleted)


def set_flag(key: str, enabled: bool, *, actor: User) -> None:
    """Switch a feature on or off for everyone (E-F3.5). Audited with the key and new value."""
    from apps.core import flags

    flags.get(key)
    flags.set_enabled(key, enabled, actor.pk)
    audit.record(
        "flag.changed", target_type="feature_flag", data={"key": key, "enabled": enabled}, actor_id=actor.pk
    )


def cancel_invite(invite: BetaInvite, *, actor: User) -> None:
    if not invite.is_usable:
        raise AdminActionRefused("not_open")
    invite.expires_at = timezone.now()
    invite.save(update_fields=["expires_at"])
    audit.record("invite.cancelled", target_type="beta_invite", target_id=invite.pk, actor_id=actor.pk)


def set_level(target: User, level: str, reason: str, *, actor: User) -> None:
    from apps.identity.models import Level

    if level not in Level.values:
        raise AdminActionRefused("level")
    _check_target(actor, target)
    _reason(reason, LEVEL_REASONS)
    target.level = level
    target.level_changed_at = timezone.now()
    target._vg_audited = True  # type: ignore[attr-defined]
    target.save(update_fields=["level", "level_changed_at"])
    audit.record(
        "user.level_set",
        target_type="user",
        target_id=target.pk,
        actor_id=actor.pk,
        data={"level": level, "reason": reason},
    )


def _end_all_sessions(target: User) -> int:
    sessions = list(UserSession.objects.filter(user=target))
    for session in sessions:
        session.end()
    return len(sessions)


def end_sessions(target: User, *, actor: User) -> int:
    _check_target(actor, target)
    count = _end_all_sessions(target)
    audit.record("user.sessions_ended", target_type="user", target_id=target.pk, actor_id=actor.pk)
    return count


def suspend_account(target: User, reason: str, *, actor: User) -> None:
    _check_target(actor, target)
    _reason(reason, SUSPENSION_REASONS)
    with transaction.atomic():
        target.is_active = False
        target._vg_audited = True  # type: ignore[attr-defined]
        target.save(update_fields=["is_active"])
        _end_all_sessions(target)
        audit.record(
            "user.suspended",
            target_type="user",
            target_id=target.pk,
            actor_id=actor.pk,
            data={"reason": reason},
        )


def reactivate_account(target: User, *, actor: User) -> None:
    _check_target(actor, target)
    if target.anonymized_at is not None:
        raise AdminActionRefused("deleted")
    target.is_active = True
    target._vg_audited = True  # type: ignore[attr-defined]
    target.save(update_fields=["is_active"])
    audit.record("user.reactivated", target_type="user", target_id=target.pk, actor_id=actor.pk)


def admin_delete_account(target: User, reason: str, *, actor: User) -> None:
    """An administrator deletes (anonymizes) someone else's account. Roles must be removed first."""
    _check_target(actor, target)
    if is_privileged(target):
        raise AdminActionRefused("has_role")
    _anonymize(target, actor_id=actor.pk, reason=_reason(reason, DELETION_REASONS))


def grant_role(target: User, role: str, *, actor: User) -> None:
    from django.contrib.auth.models import Group

    if role not in ROLE_GROUPS:
        raise AdminActionRefused("role")
    if target.anonymized_at is not None or not target.is_active:
        raise AdminActionRefused("inactive")
    target.groups.add(Group.objects.get(name=role))  # audited by the m2m signal


def revoke_role(target: User, role: str, *, actor: User) -> None:
    from django.contrib.auth.models import Group

    if role not in ROLE_GROUPS:
        raise AdminActionRefused("role")
    if target.is_superuser and not actor.is_superuser:
        raise AdminActionRefused("super_admin")
    target.groups.remove(Group.objects.get(name=role))  # audited by the m2m signal


def set_super_admin(target: User, enabled: bool, *, actor: User) -> None:
    """Only a super admin; at most MAX_SUPER_ADMINS; never removes the last one (D-071)."""
    from apps.identity.roles import MAX_SUPER_ADMINS

    if not actor.is_superuser:
        raise AdminActionRefused("super_admin")
    current = User.objects.filter(is_superuser=True, is_active=True)
    if enabled:
        if target.is_superuser:
            return
        if target.anonymized_at is not None or not target.is_active:
            raise AdminActionRefused("inactive")
        if current.count() >= MAX_SUPER_ADMINS:
            raise AdminActionRefused("limit")
    else:
        if not target.is_superuser:
            return
        if not current.exclude(pk=target.pk).exists():
            raise AdminActionRefused("last_super_admin")
    target.is_superuser = enabled
    target.is_staff = enabled
    target._vg_audited = True  # type: ignore[attr-defined]
    target.save(update_fields=["is_superuser", "is_staff"])
    audit.record(
        "user.super_admin_granted" if enabled else "user.super_admin_revoked",
        target_type="user",
        target_id=target.pk,
        actor_id=actor.pk,
    )
