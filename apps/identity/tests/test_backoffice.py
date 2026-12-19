"""E-F3.6: administration area — who sees what, and what each action does (D-071, D-075)."""

from __future__ import annotations

from typing import Any

import pytest
from django.contrib.auth.models import Group
from django.test import Client
from django.urls import reverse
from django.utils import translation

from apps.audit.models import AuditLog
from apps.identity.models import BetaInvite, Level, User

pytestmark = pytest.mark.django_db


def url(name: str, *args: Any) -> str:
    with translation.override("en"):
        return reverse(name, args=args or None)


def account(email: str, role: str | None = None, **extra: Any) -> User:
    user = User.objects.create_user(email=email, password="not-a-secret-pass-1234", **extra)
    if role:
        user.groups.add(Group.objects.get(name=role))
    return user


def client_for(user: User) -> Client:
    client = Client()
    client.force_login(user)
    return client


@pytest.fixture
def admin() -> User:
    return account("admin@example.test", "admin")


@pytest.fixture
def boss() -> User:
    return account("boss@example.test", is_superuser=True, is_staff=True)


# --- Access per role -----------------------------------------------------------------------------

SCREENS = [
    "backoffice:overview",
    "backoffice:invites",
    "backoffice:accounts",
    "backoffice:team",
    "backoffice:audit",
]


def test_anonymous_is_sent_to_sign_in(client: Client) -> None:
    response = client.get(url("backoffice:overview"))
    assert response.status_code == 302
    assert "/accounts/login/" in response["Location"]


@pytest.mark.parametrize(
    ("role", "allowed"),
    [
        (None, set()),
        ("curator", {"backoffice:overview", "backoffice:team"}),
        ("moderator", {"backoffice:overview", "backoffice:team", "backoffice:accounts"}),
        ("admin", set(SCREENS)),
    ],
)
def test_screens_per_role(role: str | None, allowed: set[str]) -> None:
    client = client_for(account("someone@example.test", role))
    for screen in SCREENS:
        expected = 200 if screen in allowed else 403
        assert client.get(url(screen)).status_code == expected, (role, screen)


def test_menu_shows_future_sections_dashed(admin: User) -> None:
    html = client_for(admin).get(url("backoffice:overview")).content.decode()
    assert 'class="soon"' in html
    assert "Moderation queue" in html
    assert "Activity log" in html


def test_curator_menu_hides_what_it_cannot_use() -> None:
    html = client_for(account("c@example.test", "curator")).get(url("backoffice:overview")).content.decode()
    assert "/manage/invites/" not in html
    assert "/manage/activity/" not in html
    assert "Open invites" not in html


def test_account_pages_link_to_the_area_only_for_roles(admin: User) -> None:
    assert b"/manage/" in client_for(admin).get(url("identity:account")).content
    assert b"/manage/" not in client_for(account("plain@example.test")).get(url("identity:account")).content


# --- Invites -------------------------------------------------------------------------------------


def test_create_invite_with_language_and_copyable_link(admin: User) -> None:
    client = client_for(admin)
    response = client.post(
        url("backoffice:invites"), {"email": "New@Example.test", "language": "pt-br", "days": "7"}
    )
    invite = BetaInvite.objects.get()
    assert invite.email == "new@example.test"
    assert invite.invited_by == admin
    html = client.get(response["Location"]).content.decode()
    assert f"/pt-br/accounts/signup/?invite={invite.code}" in html
    assert AuditLog.objects.filter(action="invite.created", actor_id=admin.pk).exists()


@pytest.mark.parametrize("existing", ["account", "invite"])
def test_duplicate_invites_are_refused(admin: User, existing: str) -> None:
    if existing == "account":
        account("taken@example.test")
    else:
        BetaInvite.objects.create(email="taken@example.test")
    client_for(admin).post(
        url("backoffice:invites"), {"email": "taken@example.test", "language": "en", "days": "14"}
    )
    assert BetaInvite.objects.filter(email="taken@example.test").count() == (
        0 if existing == "account" else 1
    )


def test_cancel_invite(admin: User) -> None:
    invite = BetaInvite.objects.create(email="x@example.test")
    client_for(admin).post(url("backoffice:invite_cancel", invite.pk))
    invite.refresh_from_db()
    assert not invite.is_usable
    assert AuditLog.objects.filter(action="invite.cancelled").exists()


# --- Accounts ------------------------------------------------------------------------------------


def test_search_and_detail(admin: User) -> None:
    target = account("findme@example.test")
    client = client_for(admin)
    assert b"findme@example.test" in client.get(url("backoffice:accounts") + "?q=findme").content
    assert client.get(url("backoffice:account", target.pk)).status_code == 200


def test_set_level_needs_a_reason(admin: User) -> None:
    target = account("t@example.test")
    client = client_for(admin)
    client.post(url("backoffice:account_level", target.pk), {"level": "trusted", "reason": ""})
    target.refresh_from_db()
    assert target.level == Level.NEW
    client.post(url("backoffice:account_level", target.pk), {"level": "trusted", "reason": "good_history"})
    target.refresh_from_db()
    assert target.level == Level.TRUSTED
    entry = AuditLog.objects.get(action="user.level_set")
    assert entry.data == {"level": "trusted", "reason": "good_history"}
    assert not AuditLog.objects.filter(action="user.access_changed").exists()  # no duplicate entry


def test_moderator_suspends_and_reactivates() -> None:
    moderator = account("mod@example.test", "moderator")
    target = account("t@example.test")
    client = client_for(moderator)
    client.post(url("backoffice:account_suspend", target.pk), {"reason": "spam"})  # no confirmation
    target.refresh_from_db()
    assert target.is_active
    client.post(url("backoffice:account_suspend", target.pk), {"reason": "spam", "confirm": "yes"})
    target.refresh_from_db()
    assert not target.is_active
    assert AuditLog.objects.get(action="user.suspended").data == {"reason": "spam"}
    client.post(url("backoffice:account_reactivate", target.pk))
    target.refresh_from_db()
    assert target.is_active


def test_moderator_cannot_touch_role_holders_or_delete(admin: User) -> None:
    moderator = account("mod@example.test", "moderator")
    client = client_for(moderator)
    client.post(url("backoffice:account_suspend", admin.pk), {"reason": "spam", "confirm": "yes"})
    admin.refresh_from_db()
    assert admin.is_active
    plain = account("p@example.test")
    assert (
        client.post(
            url("backoffice:account_delete", plain.pk), {"reason": "spam", "confirm": "yes"}
        ).status_code
        == 403
    )


def test_nobody_acts_on_their_own_account(admin: User) -> None:
    client_for(admin).post(url("backoffice:account_suspend", admin.pk), {"reason": "spam", "confirm": "yes"})
    admin.refresh_from_db()
    assert admin.is_active


def test_admin_cannot_act_on_super_admin(admin: User, boss: User) -> None:
    client_for(admin).post(url("backoffice:account_suspend", boss.pk), {"reason": "spam", "confirm": "yes"})
    boss.refresh_from_db()
    assert boss.is_active


def test_admin_deletes_an_account(admin: User) -> None:
    target = account("gone@example.test")
    client_for(admin).post(
        url("backoffice:account_delete", target.pk), {"reason": "owner_request", "confirm": "yes"}
    )
    target.refresh_from_db()
    assert target.anonymized_at is not None
    entry = AuditLog.objects.get(action="account.deleted")
    assert entry.actor_id == admin.pk
    assert entry.data == {"reason": "owner_request"}


# --- Team and roles ------------------------------------------------------------------------------


def test_admin_gives_and_removes_roles(admin: User) -> None:
    target = account("helper@example.test")
    client = client_for(admin)
    client.post(url("backoffice:team_add"), {"account": "helper@example.test", "role": "moderator"})
    assert target.groups.filter(name="moderator").exists()
    client.post(url("backoffice:team_remove", target.pk, "moderator"))
    assert not target.groups.filter(name="moderator").exists()
    actions = list(AuditLog.objects.filter(target_id=str(target.pk)).values_list("action", "actor_id"))
    assert actions == [("user.roles_added", admin.pk), ("user.roles_removed", admin.pk)]


def test_only_super_admin_manages_super_admins(admin: User, boss: User) -> None:
    target = account("second@example.test")
    response = client_for(admin).post(
        url("backoffice:team_add"), {"account": target.email, "role": "super_admin", "confirm": "yes"}
    )
    assert response.status_code == 403
    client_for(boss).post(
        url("backoffice:team_add"), {"account": target.email, "role": "super_admin", "confirm": "yes"}
    )
    target.refresh_from_db()
    assert target.is_superuser


def test_at_most_two_super_admins_and_never_zero(boss: User) -> None:
    client = client_for(boss)
    second = account("second@example.test")
    third = account("third@example.test")
    for target in (second, third):
        client.post(
            url("backoffice:team_add"), {"account": target.email, "role": "super_admin", "confirm": "yes"}
        )
    second.refresh_from_db()
    third.refresh_from_db()
    assert second.is_superuser
    assert not third.is_superuser
    client.post(url("backoffice:team_remove", second.pk, "super_admin"))
    client.post(url("backoffice:team_remove", boss.pk, "super_admin"))  # last one: refused
    boss.refresh_from_db()
    assert boss.is_superuser


# --- Activity log --------------------------------------------------------------------------------


def test_admin_sees_the_log_but_cannot_delete(admin: User) -> None:
    client = client_for(admin)
    client.post(url("backoffice:invites"), {"email": "a@example.test", "language": "en", "days": "14"})
    html = client.get(url("backoffice:audit")).content.decode()
    assert "invite.created" in html
    assert 'name="entry"' not in html
    assert client.post(url("backoffice:audit"), {"entry": "1", "confirm": "yes"}).status_code == 403


def test_super_admin_deletes_entries_with_a_trace(boss: User) -> None:
    client = client_for(boss)
    client.post(url("backoffice:invites"), {"email": "a@example.test", "language": "en", "days": "14"})
    entry = AuditLog.objects.get(action="invite.created")
    assert 'name="entry"' in client.get(url("backoffice:audit")).content.decode()
    client.post(url("backoffice:audit"), {"entry": str(entry.pk), "confirm": "yes"})
    assert not AuditLog.objects.filter(pk=entry.pk).exists()
    assert AuditLog.objects.get(action="audit.entries_deleted").data == {"ids": [entry.pk]}
