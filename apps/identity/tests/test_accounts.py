"""E-F3.3: invite-only signup, e-mail code sign-in, password sign-in, export and deletion."""

from __future__ import annotations

import json
import re
from datetime import timedelta
from typing import Any

import pytest
from allauth.account.models import EmailAddress
from django.contrib.auth.models import Group
from django.core import mail
from django.test import Client
from django.urls import reverse
from django.utils import timezone, translation

from apps.audit.models import AuditLog
from apps.identity.models import BetaInvite, User

pytestmark = pytest.mark.django_db

PASSWORD = "not-a-secret-horse-battery-42"
_CODE = re.compile(r"^\s*([A-Z0-9]{3,}(?:-[A-Z0-9]+)*)\s*$", re.MULTILINE)


def url(name: str, language: str = "en", **kwargs: Any) -> str:
    with translation.override(language):
        return reverse(name, kwargs=kwargs or None)


def last_code() -> str:
    match = _CODE.search(str(mail.outbox[-1].body))
    assert match, mail.outbox[-1].body
    return match.group(1)


def make_user(email: str = "ana@example.test", **extra: Any) -> User:
    user = User.objects.create_user(email=email, password=PASSWORD, **extra)
    EmailAddress.objects.create(user=user, email=email, verified=True, primary=True)
    return user


def sign_in(client: Client, email: str = "ana@example.test") -> None:
    response = client.post(url("account_login"), {"login": email, "password": PASSWORD})
    assert response.status_code == 302, response.content


def reauthenticate(client: Client) -> None:
    """Sensitive actions need the password again, right before them."""
    response = client.post(url("account_reauthenticate"), {"password": PASSWORD})
    assert response.status_code == 302, response.content


# --- Signup during the closed beta (D-066) ---------------------------------------------------


def test_signup_is_closed_without_invite(client: Client) -> None:
    response = client.get(url("account_signup"))
    assert b"closed" in response.content.lower()
    assert not User.objects.exists()


def test_signup_with_invite_verifies_email_by_code(client: Client) -> None:
    invite = BetaInvite.objects.create(email="Nova@Example.test")
    signup = url("account_signup", "pt-br")
    assert client.get(f"{signup}?invite={invite.code}").status_code == 200
    response = client.post(
        signup,
        {"email": "nova@example.test", "password1": PASSWORD, "password2": PASSWORD, "accept": "on"},
    )
    assert response.status_code == 302

    user = User.objects.get(email="nova@example.test")
    assert user.ui_language == "pt-br"
    invite.refresh_from_db()
    assert invite.used_by == user
    assert invite.used_at is not None

    verified = client.post(response["Location"], {"code": last_code()})
    assert EmailAddress.objects.get(user=user).verified
    assert verified["Location"] == url("creators:welcome", "pt-br")  # welcome step (D-079)
    assert AuditLog.objects.filter(action="invite.used", target_id=str(invite.pk)).exists()


def test_signup_shows_the_invited_email_and_can_resend_the_code(client: Client, settings: Any) -> None:
    """A code lasts 15 minutes: the confirmation page offers a new one, up to 2 times (2026-12-28)."""
    settings.ACCOUNT_RATE_LIMITS = False  # in real use, a new code is allowed every 3 minutes
    invite = BetaInvite.objects.create(email="nova@example.test")
    signup = url("account_signup")
    page = client.get(f"{signup}?invite={invite.code}").content.decode()
    assert 'value="nova@example.test"' in page
    assert page.index('name="password2"') < page.index('name="accept"')  # terms box just before the button
    response = client.post(
        signup,
        {"email": "nova@example.test", "password1": PASSWORD, "password2": PASSWORD, "accept": "on"},
    )
    confirm = response["Location"]
    first = last_code()
    assert b"Request new code" in client.get(confirm).content
    client.post(confirm, {"action": "resend"})
    second = last_code()
    assert len(mail.outbox) == 2
    assert second != first
    done = client.post(confirm, {"code": second}, follow=True).content.decode()
    assert EmailAddress.objects.get(email="nova@example.test").verified
    assert "User " not in done


def test_signup_rejects_an_email_other_than_the_invited_one(client: Client) -> None:
    invite = BetaInvite.objects.create(email="nova@example.test")
    signup = url("account_signup")
    client.get(f"{signup}?invite={invite.code}")
    response = client.post(
        signup, {"email": "other@example.test", "password1": PASSWORD, "password2": PASSWORD}
    )
    assert response.status_code == 200
    assert not User.objects.exists()


@pytest.mark.parametrize("state", ["expired", "used"])
def test_unusable_invite_keeps_signup_closed(client: Client, state: str) -> None:
    invite = BetaInvite.objects.create(email="nova@example.test")
    if state == "expired":
        invite.expires_at = timezone.now() - timedelta(minutes=1)
    else:
        invite.used_at = timezone.now()
    invite.save()
    response = client.get(f"{url('account_signup')}?invite={invite.code}")
    assert b"closed" in response.content.lower()


def test_open_signup_when_invites_are_switched_off(client: Client, settings: Any) -> None:
    settings.SIGNUP_INVITE_ONLY = False
    response = client.post(
        url("account_signup"),
        {"email": "free@example.test", "password1": PASSWORD, "password2": PASSWORD, "accept": "on"},
    )
    assert response.status_code == 302
    assert User.objects.filter(email="free@example.test").exists()


# --- Sign-in --------------------------------------------------------------------------------


def test_sign_in_with_password(client: Client) -> None:
    make_user()
    sign_in(client)
    assert client.get(url("identity:account")).status_code == 200


def test_sign_in_with_a_code_sent_by_email(client: Client) -> None:
    make_user()
    response = client.post(url("account_request_login_code"), {"email": "ana@example.test"})
    assert response.status_code == 302
    assert len(mail.outbox) == 1
    response = client.post(response["Location"], {"code": last_code()})
    assert response.status_code == 302
    assert client.get(url("identity:account")).status_code == 200


def test_wrong_code_does_not_sign_in(client: Client) -> None:
    make_user()
    response = client.post(url("account_request_login_code"), {"email": "ana@example.test"})
    client.post(response["Location"], {"code": "WRONG1"})
    assert client.get(url("identity:account")).status_code == 302  # back to login


def test_unknown_email_gets_no_hint(client: Client) -> None:
    response = client.post(url("account_request_login_code"), {"email": "nobody@example.test"})
    assert response.status_code == 302  # same as for a real account (no enumeration)


def test_account_page_needs_sign_in(client: Client) -> None:
    response = client.get(url("identity:account", "es"))
    assert response.status_code == 302
    assert response["Location"].startswith("/es/accounts/login/")


# --- Export and deletion (RF-ID-06) -----------------------------------------------------------


def test_export_downloads_account_data_without_secrets(client: Client) -> None:
    user = make_user()
    sign_in(client)
    reauthenticate(client)
    response = client.post(url("identity:export"))
    assert response.status_code == 200
    assert response["Content-Disposition"].startswith("attachment")
    data = json.loads(response.content)
    assert data["account"]["email"] == "ana@example.test"
    assert data["email_addresses"][0]["verified"] is True
    assert "password" not in response.content.decode()
    assert AuditLog.objects.filter(action="account.exported", target_id=str(user.pk)).exists()


def test_export_requires_confirming_the_password(client: Client) -> None:
    make_user()
    sign_in(client)
    response = client.post(url("identity:export"))
    assert response.status_code == 302
    assert "reauthenticate" in response["Location"]


def test_delete_account_anonymizes_and_signs_out(client: Client) -> None:
    user = make_user()
    sign_in(client)
    reauthenticate(client)
    response = client.post(url("identity:delete"), {"confirm": "yes"})
    assert response.status_code == 200

    user.refresh_from_db()
    assert user.email.endswith("@deleted.invalid")
    assert user.anonymized_at is not None
    assert not user.is_active
    assert not user.has_usable_password()
    assert not EmailAddress.objects.filter(user=user).exists()
    assert client.get(url("identity:account")).status_code == 302
    entry = AuditLog.objects.get(action="account.deleted")
    assert entry.target_id == str(user.pk)
    assert "ana@" not in json.dumps(entry.data)


def test_delete_needs_explicit_confirmation(client: Client) -> None:
    user = make_user()
    sign_in(client)
    reauthenticate(client)
    client.post(url("identity:delete"), {})
    user.refresh_from_db()
    assert user.anonymized_at is None


def test_privileged_account_cannot_self_delete(client: Client) -> None:
    user = make_user()
    user.groups.add(Group.objects.get(name="moderator"))
    sign_in(client)
    reauthenticate(client)
    client.post(url("identity:delete"), {"confirm": "yes"})
    user.refresh_from_db()
    assert user.anonymized_at is None


# --- Admin sign-in goes through allauth -------------------------------------------------------


def test_admin_login_redirects_to_allauth(client: Client) -> None:
    response = client.get("/admin/login/")
    assert response.status_code == 302
    assert "/accounts/login/" in response["Location"]


def test_staff_reaches_admin_after_signing_in(client: Client, settings: Any) -> None:
    if settings.MFA_ENABLED:
        pytest.skip("with MFA installed, staff must enroll a second factor first")
    make_user("boss@example.test", is_staff=True, is_superuser=True)
    sign_in(client, "boss@example.test")
    assert client.get("/admin/").status_code == 200


def test_super_admin_can_self_delete_when_another_exists(client: Client) -> None:
    make_user("other-boss@example.test", is_staff=True, is_superuser=True)
    boss = make_user("boss@example.test", is_staff=True, is_superuser=True)
    sign_in(client, "boss@example.test")
    reauthenticate(client)
    client.post(url("identity:delete"), {"confirm": "yes"})
    boss.refresh_from_db()
    assert boss.anonymized_at is not None
    assert not boss.is_superuser
    assert not boss.is_staff


def test_last_super_admin_cannot_self_delete(client: Client) -> None:
    boss = make_user("boss@example.test", is_staff=True, is_superuser=True)
    sign_in(client, "boss@example.test")
    reauthenticate(client)
    response = client.post(url("identity:delete"), {"confirm": "yes"})
    boss.refresh_from_db()
    assert boss.anonymized_at is None
    assert b"only super admin" in response.content


# --- Password recovery and e-mail wording -------------------------------------------------------


def test_password_recovery_by_email(client: Client) -> None:
    make_user()
    response = client.post(url("account_reset_password"), {"email": "ana@example.test"})
    assert response.status_code == 302
    link = re.search(r"https?://\S+/password/reset/key/\S+", str(mail.outbox[-1].body))
    assert link, mail.outbox[-1].body
    form_url = client.get(link.group(0)).get("Location") or link.group(0)
    new_password = "not-a-secret-new-password-77"
    response = client.post(form_url, {"password1": new_password, "password2": new_password})
    assert response.status_code == 302
    client.logout()
    assert (
        client.post(url("account_login"), {"login": "ana@example.test", "password": new_password}).status_code
        == 302
    )


def test_sign_in_code_email_is_clear_and_warns_against_scams(client: Client) -> None:
    make_user()
    with translation.override("pt-br"):
        client.post(url("account_request_login_code", "pt-br"), {"email": "ana@example.test"})
    message = mail.outbox[-1]
    assert "VibeGalaxy" in message.subject
    assert "10 minutos" in str(message.body)
    assert "nunca pede" in str(message.body)
