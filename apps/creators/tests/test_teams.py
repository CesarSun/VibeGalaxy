"""E-F4.2 part 3 (D-081 item 5, D-083): teams, invitations, roles, the end of a team."""

from __future__ import annotations

from collections.abc import Callable
from datetime import timedelta
from typing import Any

import pytest
from django.core.cache import cache
from django.db import IntegrityError, transaction
from django.test import Client
from django.utils import timezone

from apps.audit.models import AuditLog
from apps.creators import services, teams
from apps.creators.models import CreatorMembership, CreatorProfile, TeamInvite
from apps.creators.services import ProfileRefused
from apps.creators.tests.test_profiles import account, client_for, named, url
from apps.identity import services as identity
from apps.identity.models import User
from apps.notifications.models import EmailOutbox
from apps.notifications.services import EmailNotSendable, render

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def _fresh_limits() -> None:
    cache.clear()


def person(handle: str, name: str = "") -> User:
    user = account(f"{handle}@example.test")
    named(user, name or handle.capitalize(), handle)
    return user


@pytest.fixture
def ana() -> User:
    return person("analima", "Ana Lima")


@pytest.fixture
def rui() -> User:
    return person("ruialves", "Rui Alves")


@pytest.fixture
def team(ana: User) -> CreatorProfile:
    return teams.create(ana, "Estúdio Pixel", "@EstudioPixel")


def join(team: CreatorProfile, user: User, role: str, by: User) -> CreatorMembership:
    teams.answer(user, teams.invite(team, handle_of(user), role, actor=by).pk, accept=True)
    return CreatorMembership.objects.get(user=user, profile=team)


def handle_of(user: User) -> str:
    return services.ensure_personal_profile(user).handle or ""


def refusal(action: Callable[[], Any]) -> str:
    with pytest.raises(ProfileRefused) as error:
        action()
    return error.value.code


def text(response: Any) -> str:
    return str(response.content.decode())


# --- Creating --------------------------------------------------------------------------------------


def test_each_person_creates_one_team(ana: User, team: CreatorProfile) -> None:
    assert (team.kind, team.handle, team.personal_user) == ("team", "estudiopixel", None)
    assert teams.role_of(ana, team) == "owner"
    assert refusal(lambda: teams.create(ana, "Outra", "outra")) == "one_team"
    teams.close(team, actor=ana)
    assert teams.create(ana, "Outra", "estudiopixel").display_name == "Outra"  # the address is free


def test_a_team_needs_a_complete_person_and_a_free_address(ana: User) -> None:
    assert refusal(lambda: teams.create(account("new@example.test"), "X", "xisteam")) == "profile_first"
    for handle, code in (("analima", "taken"), ("team", "reserved"), ("a b", "invalid")):
        assert refusal(lambda h=handle: teams.create(ana, "Pixel", h)) == code  # type: ignore[misc]
    assert refusal(lambda: teams.create(ana, "  ", "pixel")) == "required"
    assert not CreatorProfile.objects.filter(kind="team").exists()


def test_being_in_another_team_does_not_use_up_the_own_one(
    ana: User, rui: User, team: CreatorProfile
) -> None:
    join(team, rui, "admin", ana)
    assert teams.why_not_create(rui) == ""


def test_a_team_is_never_a_solo_creator(ana: User, team: CreatorProfile) -> None:
    def save(kind: str) -> CreatorProfile:
        changes = services.ProfileChanges("Pixel", "estudiopixel", classification=kind)
        return services.update_profile(team, changes, actor=ana)

    assert refusal(lambda: save("solo")) == "invalid"
    assert save("indie_team").classification == "indie_team"


# --- Invitations -----------------------------------------------------------------------------------


def test_nobody_is_in_a_team_without_accepting(
    ana: User, rui: User, team: CreatorProfile, client: Client
) -> None:
    invite = teams.invite(team, "@RuiAlves", "admin", actor=ana)
    assert teams.role_of(rui, team) == ""
    assert not services.can_edit(rui, team)
    assert team not in services.editable_profiles(rui)
    page = url("creators:profile", team.handle)
    assert "Rui Alves" not in text(client.get(page))
    teams.answer(rui, invite.pk, accept=True)
    assert teams.role_of(rui, team) == "admin"
    assert not TeamInvite.objects.exists()
    shown = text(client.get(page))
    assert shown.index("Ana Lima") < shown.index("Rui Alves")
    assert refusal(lambda: teams.invite(team, "ruialves", "member", actor=ana)) == "already_member"


def test_only_the_invited_person_answers(ana: User, rui: User, team: CreatorProfile) -> None:
    invite = teams.invite(team, "ruialves", "member", actor=ana)
    lia = person("liasouza")
    assert refusal(lambda: teams.answer(lia, invite.pk, accept=True)) == "changed"
    assert (
        client_for(lia).post(url("creators:team_answer", invite.pk), {"answer": "accept"}).status_code == 302
    )
    assert teams.role_of(lia, team) == ""
    teams.cancel_invite(team, invite.pk, actor=ana)
    assert refusal(lambda: teams.answer(rui, invite.pk, accept=True)) == "changed"
    assert teams.role_of(rui, team) == ""


def test_a_no_is_respected_for_thirty_days(ana: User, rui: User, team: CreatorProfile) -> None:
    invite = teams.invite(team, "ruialves", "member", actor=ana)
    assert refusal(lambda: teams.invite(team, "ruialves", "member", actor=ana)) == "already_invited"
    teams.answer(rui, invite.pk, accept=False)
    assert not teams.invites(team).exists()
    assert refusal(lambda: teams.invite(team, "ruialves", "member", actor=ana)) == "declined_recently"
    TeamInvite.objects.update(answered_at=timezone.now() - timedelta(days=31))
    again = teams.invite(team, "ruialves", "member", actor=ana)
    assert (again.status, again.answered_at) == ("pending", None)


def test_who_may_be_invited(ana: User, rui: User, team: CreatorProfile) -> None:
    assert refusal(lambda: teams.invite(team, "nobody_here", "member", actor=ana)) == "person_not_found"
    assert refusal(lambda: teams.invite(team, "estudiopixel", "member", actor=ana)) == "person_not_found"
    assert refusal(lambda: teams.invite(team, "", "member", actor=ana)) == "required"
    assert refusal(lambda: teams.invite(team, "analima", "member", actor=ana)) == "already_member"
    assert refusal(lambda: teams.invite(team, "ruialves", "owner", actor=ana)) == "invalid_role"
    named(rui, "Rui Alves", "rui_novo")
    assert teams.invite(team, "ruialves", "member", actor=ana).user == rui  # old address still leads there


def test_limits_of_people_and_invitations(
    ana: User, rui: User, team: CreatorProfile, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(teams, "MAX_PEOPLE", 2)
    teams.invite(team, "ruialves", "member", actor=ana)
    person("liasouza")
    assert refusal(lambda: teams.invite(team, "liasouza", "member", actor=ana)) == "team_full"
    monkeypatch.setattr(teams, "MAX_PEOPLE", 20)
    monkeypatch.setattr(teams, "INVITES_PER_DAY", 1)
    assert refusal(lambda: teams.invite(team, "liasouza", "member", actor=ana)) == "too_many_invites"


def test_the_invitation_email_carries_only_the_address(ana: User, rui: User) -> None:
    team = teams.create(ana, "GANHE JÁ evil.example", "pixel")
    rui.ui_language = "pt-br"
    rui.save()
    invite = teams.invite(team, "ruialves", "member", actor=ana)
    row = EmailOutbox.objects.get(template="creators/team_invite")
    assert row.context == {"invite_id": invite.pk}
    message = render(row)
    assert message.subject == "VibeGalaxy · @pixel convidou você para a equipe"
    assert "evil.example" not in message.body
    assert "#teams" in message.body
    teams.cancel_invite(team, invite.pk, actor=ana)
    with pytest.raises(EmailNotSendable):
        render(row)


# --- Roles -----------------------------------------------------------------------------------------


def test_what_each_role_may_do(ana: User, rui: User, team: CreatorProfile) -> None:
    lia, bia = person("liasouza"), person("biacosta")
    admin, member = join(team, rui, "admin", ana), join(team, lia, "member", rui)
    assert refusal(lambda: teams.invite(team, "biacosta", "member", actor=lia)) == "forbidden"
    assert refusal(lambda: teams.invite(team, "biacosta", "admin", actor=rui)) == "owner_only"
    assert refusal(lambda: teams.set_role(team, member.pk, "admin", actor=rui)) == "owner_only"
    assert refusal(lambda: teams.remove(team, admin.pk, actor=lia)) == "forbidden"
    owner = CreatorMembership.objects.get(user=ana, profile=team)
    assert refusal(lambda: teams.remove(team, owner.pk, actor=rui)) == "forbidden"
    assert refusal(lambda: teams.set_role(team, owner.pk, "member", actor=ana)) == "invalid_role"
    assert refusal(lambda: teams.set_role(team, member.pk, "owner", actor=ana)) == "invalid_role"
    assert refusal(lambda: teams.close(team, actor=rui)) == "owner_only"
    assert refusal(lambda: teams.leave(team, actor=ana)) == "owner_stays"
    assert refusal(lambda: teams.leave(team, actor=bia)) == "changed"
    teams.set_role(team, member.pk, "admin", actor=ana)
    assert services.can_edit(lia, team)
    teams.set_role(team, member.pk, "member", actor=ana)
    assert not services.can_edit(lia, team)
    teams.remove(team, member.pk, actor=rui)
    teams.leave(team, actor=rui)
    assert [m.user for m in teams.members(team)] == [ana]
    assert AuditLog.objects.filter(action="creator.team_member_removed", actor_id=rui.pk).count() == 1


def test_a_membership_of_another_team_is_out_of_reach(ana: User, rui: User, team: CreatorProfile) -> None:
    other = teams.create(rui, "Outra", "outra_equipe")
    lia = join(other, person("liasouza"), "member", rui)
    assert refusal(lambda: teams.remove(team, lia.pk, actor=ana)) == "changed"
    assert refusal(lambda: teams.set_role(team, lia.pk, "admin", actor=ana)) == "changed"


def test_the_database_refuses_an_owner_by_invitation(rui: User, team: CreatorProfile) -> None:
    with pytest.raises(IntegrityError), transaction.atomic():
        TeamInvite.objects.create(profile=team, user=rui, role="owner")


# --- Screens ---------------------------------------------------------------------------------------


def test_the_whole_way_through_the_screens(ana: User, rui: User) -> None:
    owner, guest = client_for(ana), client_for(rui)
    assert url("creators:team_new") in text(owner.get(url("identity:account")))
    owner.post(url("creators:team_new"), {"display_name": "Pixel", "handle": "pixel"})
    team = CreatorProfile.objects.get(handle="pixel")
    page = url("creators:team", team.pk)
    assert url("creators:team_new") not in text(owner.get(url("identity:account")))
    assert owner.get(url("creators:team_new")).status_code == 302
    assert guest.get(page).status_code == 404
    refused = owner.post(url("creators:team_invite", team.pk), {"handle": "@nobody", "role": "member"})
    assert "We didn&#x27;t find a person" in text(refused) or "didn't find a person" in text(refused)
    assert 'value="@nobody"' in text(refused)
    owner.post(url("creators:team_invite", team.pk), {"handle": "@ruialves", "role": "member"})
    invite = TeamInvite.objects.get()
    assert "invited, waiting" in text(owner.get(page))
    assert url("creators:team_answer", invite.pk) in text(guest.get(url("identity:account")))
    assert guest.get(page).status_code == 404
    answered = guest.post(url("creators:team_answer", invite.pk), {"answer": "accept"})
    assert answered["Location"] == page
    seen = text(guest.get(page))
    assert "Leave the team" in seen
    assert url("creators:team_invite", team.pk) not in seen
    assert url("creators:team_edit", team.pk) not in seen
    for name in ("team_edit", "team_handle_check"):
        assert guest.get(url(f"creators:{name}", team.pk)).status_code == 404
    guest.post(url("creators:team_leave", team.pk))
    assert guest.get(page).status_code == 404
    owner.post(url("creators:team_close", team.pk))
    assert owner.get(page).status_code == 200  # without the box ticked nothing happens
    owner.post(url("creators:team_close", team.pk), {"confirm": "yes"})
    assert owner.get(page).status_code == 404
    assert Client().get(url("creators:profile", "pixel")).status_code == 404


def test_editing_the_team_does_not_touch_the_person(ana: User, team: CreatorProfile) -> None:
    client = client_for(ana)
    address = url("creators:team_edit", team.pk)
    assert 'value="solo"' not in text(client.get(address))
    data = {"display_name": "Pixel Novo", "handle": "pixel_novo", "classification": "indie_team"}
    assert client.post(address, data)["Location"] == address
    team.refresh_from_db()
    assert (team.display_name, team.handle, team.classification) == ("Pixel Novo", "pixel_novo", "indie_team")
    assert services.ensure_personal_profile(ana).handle == "analima"
    check = client.get(url("creators:team_handle_check", team.pk), {"h": "analima"}).json()
    assert check["ok"] is False
    assert client.get(url("creators:team_new_check"), {"h": "analima"}).json()["ok"] is False
    assert client.get(url("creators:team_edit", services.ensure_personal_profile(ana).pk)).status_code == 404


# --- The end ---------------------------------------------------------------------------------------


def test_the_team_goes_to_the_oldest_administrator(ana: User, rui: User, team: CreatorProfile) -> None:
    join(team, person("liasouza"), "member", ana)
    join(team, rui, "admin", ana)
    join(team, person("biacosta"), "admin", ana)
    identity.delete_account(ana)
    team.refresh_from_db()
    assert (team.status, teams.role_of(rui, team)) == ("active", "owner")
    assert teams.members(team).count() == 3
    row = EmailOutbox.objects.get(template="creators/team_inherited")
    assert (row.user_id, "@estudiopixel" in render(row).body) == (rui.pk, True)


def test_without_an_administrator_the_team_closes(ana: User, rui: User, team: CreatorProfile) -> None:
    join(team, rui, "member", ana)
    teams.invite(team, handle_of(person("liasouza")), "member", actor=ana)
    identity.delete_account(ana)
    team.refresh_from_db()
    assert (team.status, team.handle, team.display_name) == ("anonymized", None, "")
    assert not teams.of(rui).exists()
    assert not TeamInvite.objects.exists()


def test_a_deleted_guest_leaves_no_invitation(ana: User, rui: User, team: CreatorProfile) -> None:
    teams.invite(team, "ruialves", "member", actor=ana)
    exported = identity.export_account(rui)
    assert exported["team_invites"] == [{"team": "estudiopixel", "role": "member", "status": "pending"}]
    identity.delete_account(rui)
    assert not TeamInvite.objects.exists()
