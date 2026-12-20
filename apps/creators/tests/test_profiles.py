"""E-F4.1 (D-079): public profiles, handle, editing, classification, directory, lifecycle."""

from __future__ import annotations

import json
from typing import Any

import pytest
from django.contrib.auth.models import Group
from django.test import Client
from django.urls import reverse
from django.utils import translation

from apps.audit.models import AuditLog
from apps.creators import services
from apps.creators.models import CreatorMembership, CreatorProfile, HandleRedirect
from apps.identity import services as identity
from apps.identity.models import User
from apps.moderation.models import ModerationCase

pytestmark = pytest.mark.django_db


def url(name: str, *args: Any) -> str:
    with translation.override("en"):
        return reverse(name, args=args or None)


def account(email: str = "ana@example.test", role: str | None = None) -> User:
    user = User.objects.create_user(email=email, password="not-a-secret-pass-1234")
    if role:
        user.groups.add(Group.objects.get(name=role))
    return user


def client_for(user: User) -> Client:
    client = Client()
    client.force_login(user)
    return client


def named(user: User, name: str = "Ana Lima", handle: str = "analima") -> CreatorProfile:
    return services.set_identity(services.ensure_personal_profile(user), name, handle, actor=user)


# --- Profile per account --------------------------------------------------------------------------


def test_every_account_gets_one_personal_profile_with_owner_membership() -> None:
    user = account()
    profile = CreatorProfile.objects.get(personal_user=user)
    assert profile.kind == "personal"
    assert profile.handle is None
    assert profile.classification == "pending"
    assert CreatorMembership.objects.get(user=user, profile=profile).role == "owner"
    assert services.ensure_personal_profile(user) == profile


def test_profile_without_name_and_address_is_not_listed_nor_reachable() -> None:
    user = account()
    assert not services.is_complete(services.personal_profile(user))
    assert list(services.directory()) == []


# --- Handle ------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("value", "problem"),
    [
        ("ana", None),
        ("Ana_Lima", None),
        ("@ana", None),
        ("ab", "invalid"),
        ("a" * 31, "invalid"),
        ("ana lima", "invalid"),
        ("ana-lima", "invalid"),
        ("ana.lima", "invalid"),
        ("___", "invalid"),
        ("admin", "reserved"),
        ("Vibe_Galaxy", "reserved"),
        ("creators", "reserved"),
    ],
)
def test_handle_rules(value: str, problem: str | None) -> None:
    assert services.handle_problem(value) == problem


def test_handle_is_unique_ignoring_case() -> None:
    named(account())
    other = account("bia@example.test")
    assert services.handle_problem("AnaLima", services.personal_profile(other)) == "taken"
    with pytest.raises(services.ProfileRefused) as error:
        named(other, "Bia", "ANALIMA")
    assert error.value.code == "taken"


def test_changing_handle_keeps_old_address_as_redirect_and_blocks_it_for_others() -> None:
    user = account()
    profile = named(user)
    profile = named(user, handle="ana_new")
    assert HandleRedirect.objects.filter(profile=profile, old_handle="analima").exists()
    assert services.find_by_handle("analima") == (None, "ana_new")
    assert (
        services.handle_problem("analima", services.personal_profile(account("bia@example.test"))) == "taken"
    )
    named(user, handle="analima")  # taking it back removes the redirect
    assert not HandleRedirect.objects.filter(old_handle="analima").exists()
    assert HandleRedirect.objects.filter(old_handle="ana_new").exists()


def test_suggestions_come_from_the_name_and_are_free() -> None:
    named(account())
    suggestions = services.suggest_handles("Ana Lima")
    assert "analima" not in suggestions
    assert suggestions
    assert all(services.handle_problem(s) is None for s in suggestions)
    assert services.suggest_handles("Jõao Ção")[0] == "joaocao"


# --- Editing -----------------------------------------------------------------------------------------


def test_update_profile_cleans_links_and_records_audit() -> None:
    user = account()
    profile = named(user)
    profile = services.update_profile(
        profile,
        services.ProfileChanges(
            display_name="  Ana   Lima ",
            handle="analima",
            bio="Planilhas para a vida real",
            location="Belo Horizonte",
            links=("anafaz.com.br", "https://github.com/ana", "", "https://www.amazon.com.br/x"),
            classification="solo",
        ),
        actor=user,
        language="pt-br",
    )
    assert profile.display_name == "Ana Lima"
    assert profile.bio_language == "pt-br"
    assert [link["kind"] for link in profile.links] == ["website", "github", "amazon"]
    assert profile.links[0]["url"] == "https://anafaz.com.br"
    assert profile.classification == "solo"
    log = AuditLog.objects.filter(action="creator.profile_updated").last()
    assert log is not None
    assert (log.data["classification_from"], log.data["classification_to"]) == ("pending", "solo")
    assert "analima" not in json.dumps(log.data)


@pytest.mark.parametrize(
    "link",
    ["javascript:alert(1)", "ftp://x.com", "https://user:pw@x.com", "https://localhost", "https://a b.com"],
)
def test_unsafe_links_are_refused(link: str) -> None:
    with pytest.raises(services.ProfileRefused) as error:
        services.clean_links([link])
    assert error.value.code == "invalid_link"


def test_at_most_six_links() -> None:
    with pytest.raises(services.ProfileRefused):
        services.clean_links([f"https://site{n}.com" for n in range(7)])


def test_only_members_with_admin_rights_can_edit() -> None:
    owner = account()
    profile = named(owner)
    stranger = account("x@example.test")
    with pytest.raises(services.ProfileRefused) as error:
        services.set_identity(profile, "Hack", "hacked", actor=stranger)
    assert error.value.code == "forbidden"
    CreatorMembership.objects.create(user=stranger, profile=profile, role="member")
    assert not services.can_edit(stranger, profile)


def test_pending_cannot_be_declared() -> None:
    user = account()
    profile = services.update_profile(
        named(user), services.ProfileChanges("Ana", "analima", classification="solo"), actor=user
    )
    with pytest.raises(services.ProfileRefused):
        services.update_profile(
            profile, services.ProfileChanges("Ana", "analima", classification="pending"), actor=user
        )


# --- Correction by moderation and contest ------------------------------------------------------------


def test_correction_locks_classification_and_creator_can_contest_once() -> None:
    owner = account()
    mod = account("mod@example.test", "moderator")
    profile = named(owner)
    profile = services.update_profile(
        profile, services.ProfileChanges("Ana", "analima", classification="solo"), actor=owner
    )
    profile = services.correct_classification(profile, "established", actor=mod, note="big group")
    assert profile.classification == "established"
    assert profile.classification_source == "moderation"
    assert profile.classification_case_id is not None
    case = ModerationCase.objects.get(pk=profile.classification_case_id)
    assert (case.kind, case.status, case.decision) == ("correction", "decided", "approve")
    assert services.contest_state(profile) == "can_contest"

    with pytest.raises(services.ProfileRefused) as error:
        services.update_profile(
            profile, services.ProfileChanges("Ana", "analima", classification="solo"), actor=owner
        )
    assert error.value.code == "classification_locked"

    services.contest_classification(profile, "I work alone.", actor=owner)
    assert services.contest_state(profile) == "contested"
    appeal = ModerationCase.objects.get(appeal_of=case)
    assert appeal.reports.get().reporter_id == owner.pk
    with pytest.raises(services.ProfileRefused) as error:
        services.contest_classification(profile, "again", actor=owner)
    assert error.value.code == "already_appealed"


def test_accepted_contest_restores_the_declared_classification() -> None:
    from apps.moderation import services as moderation

    owner = account()
    mod = account("mod@example.test", "moderator")
    profile = services.update_profile(
        named(owner), services.ProfileChanges("Ana", "analima", classification="solo"), actor=owner
    )
    profile = services.correct_classification(profile, "startup", actor=mod)
    services.contest_classification(profile, "No company.", actor=owner)
    appeal = ModerationCase.objects.get(kind="dispute")
    moderation.decide(appeal, "approve", "meets_rules", actor_id=mod.pk)
    profile.refresh_from_db()
    assert (profile.classification, profile.classification_source, profile.classification_case_id) == (
        "solo",
        "self",
        None,
    )


# --- Directory and Independent filter ----------------------------------------------------------------


def _with_class(email: str, handle: str, classification: str) -> CreatorProfile:
    user = account(email)
    profile = named(user, handle.title(), handle)
    if classification != "pending":
        profile = services.update_profile(
            profile,
            services.ProfileChanges(handle.title(), handle, classification=classification),
            actor=user,
        )
    return profile


def test_directory_filters_and_puts_independents_first() -> None:
    big = _with_class("big@example.test", "bigco", "established")
    solo = _with_class("solo@example.test", "solo1", "solo")
    pending = _with_class("pend@example.test", "pend1", "pending")
    startup = _with_class("st@example.test", "start1", "startup")
    everyone = list(services.directory())
    assert set(everyone[:2]) == {solo, pending}
    assert set(everyone[2:]) == {big, startup}
    assert set(services.directory("independent")) == {solo, pending}
    assert list(services.directory("established")) == [big]


# --- Account lifecycle --------------------------------------------------------------------------------


def test_export_includes_the_profile() -> None:
    user = account()
    named(user)
    data = identity.export_account(user)
    assert data["creator_profiles"][0]["handle"] == "analima"
    assert data["creator_profiles"][0]["role"] == "owner"


def test_deleting_the_account_anonymizes_the_profile_and_frees_nothing_identifying() -> None:
    user = account()
    profile = named(user)
    named(user, handle="ana_two")
    identity.delete_account(user)
    profile.refresh_from_db()
    assert profile.status == "anonymized"
    assert profile.personal_user_id is None
    assert profile.handle is None
    assert profile.display_name == ""
    assert not HandleRedirect.objects.filter(profile=profile).exists()
    assert not CreatorMembership.objects.filter(user=user).exists()
    assert services.find_by_handle("ana_two") == (None, None)


# --- Screens ----------------------------------------------------------------------------------------------


def test_public_profile_is_cacheable_has_no_cookies_and_is_noindex_without_content() -> None:
    named(account())
    response = Client().get(url("creators:profile", "analima"))
    assert response.status_code == 200
    assert "public" in response["Cache-Control"]
    assert not response.cookies
    html = response.content.decode()
    assert "Ana Lima" in html
    assert 'content="noindex, nofollow"' in html
    assert "csrfmiddlewaretoken" not in html


def test_old_and_uppercase_addresses_redirect_permanently() -> None:
    user = account()
    named(user)
    named(user, handle="ana_new")
    response = Client().get(url("creators:profile", "analima"))
    assert response.status_code == 301
    assert response["Location"] == url("creators:profile", "ana_new")
    response = Client().get(url("creators:profile", "ANA_NEW"))
    assert response.status_code == 301
    assert Client().get(url("creators:profile", "nobody")).status_code == 404


def test_links_on_profile_are_nofollow_and_never_javascript() -> None:
    user = account()
    profile = named(user)
    services.update_profile(
        profile, services.ProfileChanges("Ana", "analima", links=("https://itch.io/ana",)), actor=user
    )
    html = Client().get(url("creators:profile", "analima")).content.decode()
    assert 'rel="nofollow ugc noopener"' in html
    assert ">itch.io<" in html


def test_owner_state_only_true_for_the_owner() -> None:
    owner = account()
    named(owner)
    target = url("creators:owner_state") + "?h=analima"
    assert json.loads(client_for(owner).get(target).content) == {"owner": True}
    assert json.loads(client_for(account("x@example.test")).get(target).content) == {"owner": False}
    assert json.loads(Client().get(target).content) == {"owner": False}


def test_welcome_saves_name_and_address_and_marks_onboarded() -> None:
    user = account()
    client = client_for(user)
    assert client.get(url("creators:welcome")).status_code == 200
    response = client.post(url("creators:welcome"), {"display_name": "Ana Lima", "handle": "AnaLima"})
    assert response.status_code == 302
    user.refresh_from_db()
    assert user.onboarded_at is not None
    assert services.personal_profile(user).handle == "analima"  # type: ignore[union-attr]


def test_welcome_can_be_skipped_and_account_page_reminds() -> None:
    user = account()
    client = client_for(user)
    response = client.post(url("creators:welcome"), {"action": "skip"})
    assert response["Location"] == url("identity:account")
    user.refresh_from_db()
    assert user.onboarded_at is not None
    page = client.get(url("identity:account")).content.decode()
    assert url("creators:welcome") in page


def test_welcome_shows_errors_and_keeps_values() -> None:
    named(account())
    client = client_for(account("bia@example.test"))
    response = client.post(url("creators:welcome"), {"display_name": "Bia", "handle": "analima"})
    assert response.status_code == 200
    html = response.content.decode()
    assert 'aria-invalid="true"' in html
    assert 'value="Bia"' in html


def test_handle_check_endpoint() -> None:
    client = client_for(account())
    ok = json.loads(client.get(url("creators:handle_check") + "?h=livre_1").content)
    bad = json.loads(client.get(url("creators:handle_check") + "?h=admin").content)
    assert ok["ok"] is True
    assert bad["ok"] is False
    assert bad["message"]
    assert Client().get(url("creators:handle_check") + "?h=x").status_code == 302  # sign-in required


def test_edit_screen_saves_everything() -> None:
    user = account()
    named(user)
    client = client_for(user)
    assert client.get(url("creators:edit")).status_code == 200
    response = client.post(
        url("creators:edit"),
        {
            "display_name": "Ana L.",
            "handle": "analima",
            "bio": "Bio",
            "location": "BH",
            "links": ["https://ana.dev", ""],
            "classification": "indie_team",
        },
    )
    assert response.status_code == 302
    profile = services.personal_profile(user)
    assert profile is not None
    assert (profile.display_name, profile.classification, profile.links[0]["url"]) == (
        "Ana L.",
        "indie_team",
        "https://ana.dev",
    )


def test_signup_redirects_to_welcome() -> None:
    from django.conf import settings

    assert settings.ACCOUNT_SIGNUP_REDIRECT_URL == "creators:welcome"


def test_directory_page_is_public_and_filters() -> None:
    _with_class("solo@example.test", "solo1", "solo")
    _with_class("big@example.test", "bigco", "established")
    response = Client().get(url("creators:directory") + "?f=independent")
    assert "public" in response["Cache-Control"]
    html = response.content.decode()
    assert "Solo1" in html
    assert "Bigco" not in html
    assert Client().get(url("creators:directory") + "?f=bogus").status_code == 200


def test_backoffice_correction_requires_moderate_capability() -> None:
    owner = account()
    profile = named(owner)
    target = url("creators_backoffice:classification", profile.pk)
    data = {"classification": "startup", "confirm": "yes"}
    assert client_for(account("cur@example.test", "curator")).post(target, data).status_code == 403
    response = client_for(account("mod@example.test", "moderator")).post(target, data)
    assert response.status_code == 302
    profile.refresh_from_db()
    assert profile.classification == "startup"
    assert (
        client_for(account("mod2@example.test", "moderator"))
        .get(url("creators_backoffice:profiles") + f"?id={profile.pk}")
        .status_code
        == 200
    )


def test_contest_screen_flow() -> None:
    owner = account()
    profile = named(owner)
    services.correct_classification(profile, "startup", actor=account("mod@example.test", "moderator"))
    client = client_for(owner)
    page = client.get(url("creators:edit")).content.decode()
    assert url("creators:contest") in page
    client.post(url("creators:contest"), {"text": "I am alone."})
    assert ModerationCase.objects.filter(kind="dispute").count() == 1
