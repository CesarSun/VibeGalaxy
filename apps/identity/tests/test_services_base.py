"""E-F3.5 in identity: invites by e-mail and the feature switches page."""

from __future__ import annotations

from collections.abc import Callable
from contextlib import AbstractContextManager
from typing import Any

import pytest
from django.core import mail
from django.test import Client
from django.utils import timezone

from apps.audit.models import AuditLog
from apps.core import flags
from apps.identity.models import BetaInvite, User
from apps.identity.tests.test_backoffice import account, client_for, url
from apps.notifications.models import EmailOutbox

Capture = Callable[..., AbstractContextManager[list[Callable[[], Any]]]]
pytestmark = pytest.mark.django_db


@pytest.fixture
def admin() -> User:
    return account("admin@example.test", "admin")


def test_invite_is_emailed_in_its_language(admin: User, django_capture_on_commit_callbacks: Capture) -> None:
    with django_capture_on_commit_callbacks(execute=True):
        client_for(admin).post(
            url("backoffice:invites"),
            {"email": "new@example.test", "language": "es", "days": "7", "send_email": "1"},
        )
    invite = BetaInvite.objects.get()
    assert len(mail.outbox) == 1
    message = mail.outbox[0]
    assert message.to == ["new@example.test"]
    assert f"/es/accounts/signup/?invite={invite.code}" in str(message.body)
    assert "beta" in message.subject.lower()
    outbox = EmailOutbox.objects.get()
    assert outbox.context == {"invite_id": invite.pk}  # no link or code stored in the outbox
    assert AuditLog.objects.filter(action="invite.emailed", target_id=str(invite.pk)).exists()


def test_invite_without_the_box_is_not_emailed(
    admin: User, django_capture_on_commit_callbacks: Capture
) -> None:
    with django_capture_on_commit_callbacks(execute=True):
        client_for(admin).post(
            url("backoffice:invites"), {"email": "n@example.test", "language": "en", "days": "7"}
        )
    assert mail.outbox == []


def test_resend_and_cancelled_invite(admin: User, django_capture_on_commit_callbacks: Capture) -> None:
    invite = BetaInvite.objects.create(email="x@example.test", invited_by=admin)
    client = client_for(admin)
    with django_capture_on_commit_callbacks(execute=True):
        client.post(url("backoffice:invite_email", invite.pk))
    assert len(mail.outbox) == 1
    invite.expires_at = timezone.now()
    invite.save()
    with django_capture_on_commit_callbacks(execute=True):
        client.post(url("backoffice:invite_email", invite.pk))
    assert len(mail.outbox) == 1  # closed invites are not sent


def test_invite_cancelled_before_delivery_is_not_sent(admin: User) -> None:
    invite = BetaInvite.objects.create(email="y@example.test", invited_by=admin)
    from apps.identity import services
    from apps.notifications import services as notifications

    services.email_invite(invite, actor=admin)  # queued, not delivered yet (no commit in this test)
    services.cancel_invite(invite, actor=admin)
    row = EmailOutbox.objects.get()
    assert notifications.deliver_now(row.pk) == "failed"
    assert mail.outbox == []


def test_only_admins_see_the_switches(client: Client) -> None:
    moderator = account("mod@example.test", "moderator")
    assert client_for(moderator).get(url("backoffice:flags")).status_code == 403
    admin = account("a2@example.test", "admin")
    html = client_for(admin).get(url("backoffice:flags")).content.decode()
    assert "signup_invite_only" in html


def test_switch_needs_confirmation_and_is_audited(admin: User) -> None:
    client = client_for(admin)
    client.post(url("backoffice:flags"), {"key": "signup_invite_only", "enabled": "0"})
    assert flags.is_enabled("signup_invite_only") is True  # not confirmed
    client.post(url("backoffice:flags"), {"key": "signup_invite_only", "enabled": "0", "confirm": "yes"})
    assert flags.is_enabled("signup_invite_only") is False
    entry = AuditLog.objects.get(action="flag.changed")
    assert entry.data == {"key": "signup_invite_only", "enabled": False}
    assert client.post(url("backoffice:flags"), {"key": "made_up", "confirm": "yes"}).status_code == 403


def test_switching_off_invites_opens_signup(admin: User, client: Client) -> None:
    flags.set_enabled("signup_invite_only", False, actor_id=admin.pk)
    response = client.post(
        url("account_signup"),
        {
            "email": "free@example.test",
            "password1": "not-a-secret-pass-9876",
            "password2": "not-a-secret-pass-9876",
            "accept": "on",
        },
    )
    assert response.status_code == 302
    assert User.objects.filter(email="free@example.test").exists()
