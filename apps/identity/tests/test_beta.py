"""E-F4.7 part 1 (D-091): legal pages, footer and beta notice, accepting the terms, feedback."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

import pytest
from django.contrib.auth.models import Group
from django.core.cache import cache
from django.test import Client, override_settings
from django.urls import reverse
from django.utils import timezone, translation

from apps.core import legal
from apps.identity import services
from apps.identity.models import BetaInvite, Feedback, InviteRequest, User
from apps.identity.tests.test_accounts import PASSWORD, make_user, sign_in
from apps.notifications.models import EmailOutbox

pytestmark = pytest.mark.django_db


def url(name: str, language: str = "en", **kwargs: Any) -> str:
    with translation.override(language):
        return reverse(name, kwargs=kwargs or None)


@pytest.fixture(autouse=True)
def _clear_cache() -> None:
    cache.clear()


# --- Legal pages ------------------------------------------------------------------------------


@pytest.mark.parametrize("language", ["pt-br", "en", "es"])
@pytest.mark.parametrize("key", legal.DOCUMENTS)
def test_every_legal_text_has_title_summary_and_sections(key: str, language: str) -> None:
    document = legal.read(key, language)
    assert document.title
    assert len(document.summary) >= 4
    assert len(document.sections) >= 4
    assert all(s.blocks for s in document.sections)


def test_the_three_languages_have_the_same_sections() -> None:
    for key in legal.DOCUMENTS:
        counts = {len(legal.read(key, language).sections) for language in ("pt-br", "en", "es")}
        assert len(counts) == 1, key


@override_settings(OPERATOR_NAME="", CONTACT_EMAIL="")
def test_legal_page_is_public_and_shows_placeholders_until_filled(client: Client) -> None:
    response = client.get(url("core:terms", "pt-br"))
    assert response.status_code == 200
    assert "public" in response["Cache-Control"]
    assert not response.cookies
    text = response.content.decode()
    assert "Em poucas palavras" in text
    assert "(a preencher)" in text
    assert "{operator}" not in text
    assert 'id="changes"' in text


@override_settings(OPERATOR_NAME="Pessoa Exemplo", CONTACT_EMAIL="contato@example.test")
def test_legal_page_fills_operator_and_contact(client: Client) -> None:
    text = client.get(url("core:privacy", "es")).content.decode()
    assert "Pessoa Exemplo" in text
    assert "contato@example.test" in text
    footer = client.get(url("core:about")).content.decode()
    assert 'href="mailto:contato@example.test"' in footer
    assert 'id="changes"' not in footer  # "how it works" has no version


def test_footer_beta_notice_and_feedback_button_on_public_pages(client: Client) -> None:
    text = client.get(url("catalog:explore")).content.decode()
    for name in ("core:terms", "core:privacy", "core:rules", "core:copyright", "core:about"):
        assert f'href="{url(name)}"' in text
    assert f'data-vg-beta="{legal.VERSION.isoformat()}"' in text
    assert 'class="vg-fab"' in text
    assert 'id="vg-feedback"' in text
    assert "csrfmiddlewaretoken" not in text  # the dialog stays cacheable


# --- Accepting the terms ----------------------------------------------------------------------


def _signup(client: Client, **extra: str) -> Any:
    invite = BetaInvite.objects.create(email="nova@example.test")
    signup = url("account_signup")
    client.get(f"{signup}?invite={invite.code}")
    data = {"email": "nova@example.test", "password1": PASSWORD, "password2": PASSWORD, **extra}
    return client.post(signup, data)


def test_signup_needs_the_terms_accepted(client: Client) -> None:
    response = _signup(client)
    assert response.status_code == 200
    assert not User.objects.exists()
    page = client.get(url("account_signup")).content.decode()
    assert f'href="{url("core:terms")}"' in page


def test_signup_keeps_the_accepted_version(client: Client) -> None:
    assert _signup(client, accept="on").status_code == 302
    user = User.objects.get(email="nova@example.test")
    assert user.terms_version == legal.VERSION
    assert user.terms_accepted_at is not None
    assert not services.needs_terms(user)


def test_profile_asks_to_accept_again_when_the_terms_change(client: Client) -> None:
    user = make_user()
    user.terms_version = date(2026, 1, 1)
    user.save()
    sign_in(client)
    page = client.get(url("identity:account")).content.decode()
    assert url("identity:accept_terms") in page
    assert client.post(url("identity:accept_terms")).status_code == 302
    user.refresh_from_db()
    assert user.terms_version == legal.VERSION
    assert url("identity:accept_terms") not in client.get(url("identity:account")).content.decode()


# --- Feedback ---------------------------------------------------------------------------------


def _fetch(client: Client, data: dict[str, str]) -> Any:
    return client.post(url("identity:feedback"), data, HTTP_X_REQUESTED_WITH="fetch")


def test_visitor_sends_feedback_from_the_dialog() -> None:
    client = Client(enforce_csrf_checks=True)
    client.get(url("identity:feedback"))  # what the dialog does first: gets the form cookie
    token = client.cookies["csrftoken"].value
    response = client.post(
        url("identity:feedback", "pt-br"),
        {"mood": "great", "text": " Gostei! ", "path": "/pt-br/collections/?x=1", "email": "V@Example.test"},
        HTTP_X_REQUESTED_WITH="fetch",
        HTTP_X_CSRFTOKEN=token,
    )
    assert response.status_code == 200
    assert response.json()["ok"]
    item = Feedback.objects.get()
    assert (item.mood, item.text, item.path, item.email, item.language) == (
        "great",
        "Gostei!",
        "/pt-br/collections/",
        "v@example.test",
        "pt-br",
    )
    assert item.user is None


def test_feedback_needs_the_form_cookie() -> None:
    client = Client(enforce_csrf_checks=True)
    response = client.post(url("identity:feedback"), {"mood": "ok"}, HTTP_X_REQUESTED_WITH="fetch")
    assert response.status_code == 403
    assert not Feedback.objects.exists()


def test_feedback_without_javascript_and_checks(client: Client) -> None:
    page = client.get(url("identity:feedback") + "?from=/en/collections/")
    assert 'value="/en/collections/"' in page.content.decode()
    assert (
        client.get(url("identity:feedback") + "?from=https://evil.test/").content.decode().count("evil.test")
        == 0
    )
    assert client.post(url("identity:feedback"), {"text": "no mood"}).status_code == 400
    assert _fetch(client, {"mood": "meh"}).status_code == 400
    assert _fetch(client, {"mood": "ok", "text": "x" * 1001}).status_code == 400
    assert client.post(url("identity:feedback"), {"mood": "bad"}).status_code == 200
    assert _fetch(client, {"mood": "ok", "website": "spam"}).json()["ok"]  # honeypot: silently dropped
    assert Feedback.objects.count() == 1


def test_signed_in_feedback_is_linked_and_limited(client: Client) -> None:
    user = make_user()
    sign_in(client)
    for _n in range(services.FEEDBACK_PER_HOUR):
        assert _fetch(client, {"mood": "ok", "email": "ignored@example.test"}).status_code == 200
    assert _fetch(client, {"mood": "ok"}).status_code == 400
    assert Feedback.objects.filter(user=user, email="").count() == services.FEEDBACK_PER_HOUR
    assert len(services.export_account(user)["feedback"]) == services.FEEDBACK_PER_HOUR
    services.delete_account(user)
    assert not Feedback.objects.filter(user=user).exists()


def test_team_reads_feedback_in_the_administration(client: Client) -> None:
    item = Feedback.objects.create(mood="bad", text="The search is slow", path="/en/")
    make_user("visitor@example.test")
    sign_in(client, "visitor@example.test")
    assert client.get(url("backoffice:feedback")).status_code in (302, 403)

    curator = make_user("cura@example.test")
    curator.groups.add(Group.objects.get(name="curator"))
    client.logout()
    sign_in(client, "cura@example.test")
    page = client.get(url("backoffice:feedback")).content.decode()
    assert "The search is slow" in page
    client.post(url("backoffice:feedback_mark", pk=item.pk), {"read": "1"})
    item.refresh_from_db()
    assert item.status == Feedback.Status.READ
    assert "The search is slow" not in client.get(url("backoffice:feedback")).content.decode()


# --- Invite requests (part 2) -----------------------------------------------------------------


def test_closed_signup_offers_to_ask_for_an_invite(client: Client) -> None:
    page = client.get(url("account_signup", "pt-br")).content.decode()
    assert "beta fechado" in page
    assert f'action="{url("identity:request_invite", "pt-br")}"' in page


def test_asking_for_an_invite(client: Client) -> None:
    target = url("identity:request_invite", "es")
    assert client.post(target, {"email": "not-an-email"}).status_code == 400
    assert client.post(target, {"email": "a@example.test", "plans": "x" * 201}).status_code == 400
    response = client.post(target, {"email": " Bia@Example.test ", "plans": "un juego de cartas"})
    assert response.status_code == 200
    item = InviteRequest.objects.get()
    assert (item.email, item.plans, item.language, item.status) == (
        "bia@example.test",
        "un juego de cartas",
        "es",
        "waiting",
    )
    # Same answer again, for an account or an open invite: never tells which e-mails exist.
    make_user("ana@example.test")
    BetaInvite.objects.create(email="open@example.test")
    for email in ("bia@example.test", "ana@example.test", "open@example.test"):
        assert client.post(target, {"email": email}).status_code == 200
    assert InviteRequest.objects.count() == 1
    assert client.post(target, {"email": "bot@example.test", "website": "x"}).status_code == 200
    assert InviteRequest.objects.count() == 1


def test_invite_requests_are_limited(client: Client) -> None:
    target = url("identity:request_invite")
    for n in range(services.INVITE_REQUESTS_PER_HOUR):
        client.post(target, {"email": f"p{n}@example.test"})
    assert client.post(target, {"email": "late@example.test"}).status_code == 400
    assert InviteRequest.objects.count() == services.INVITE_REQUESTS_PER_HOUR


def test_team_accepts_or_refuses_requests(client: Client) -> None:
    admin = make_user("adm@example.test")
    admin.groups.add(Group.objects.get(name="admin"))
    sign_in(client, "adm@example.test")
    yes = InviteRequest.objects.create(email="yes@example.test", plans="planilhas", language="pt-br")
    no = InviteRequest.objects.create(email="no@example.test")
    page = client.get(url("backoffice:invite_requests")).content.decode()
    assert "yes@example.test" in page
    assert "planilhas" in page

    client.post(url("backoffice:invite_request_decide", pk=yes.pk), {"decision": "accept"})
    yes.refresh_from_db()
    assert yes.status == "accepted"
    assert yes.invite is not None
    assert yes.invite.language == "pt-br"
    assert yes.invite.is_usable
    assert EmailOutbox.objects.filter(to_address="yes@example.test", language="pt-br").exists()

    client.post(url("backoffice:invite_request_decide", pk=no.pk), {"decision": "refuse"})
    no.refresh_from_db()
    assert no.status == "refused"
    assert not BetaInvite.objects.filter(email="no@example.test").exists()
    client.post(url("backoffice:invite_request_decide", pk=no.pk), {"decision": "accept"})  # already answered
    assert not BetaInvite.objects.filter(email="no@example.test").exists()


def test_refused_requests_are_erased_after_90_days() -> None:
    old = InviteRequest.objects.create(
        email="old@example.test", status="refused", decided_at=timezone.now() - timedelta(days=91)
    )
    recent = InviteRequest.objects.create(
        email="recent@example.test", status="refused", decided_at=timezone.now() - timedelta(days=10)
    )
    waiting = InviteRequest.objects.create(email="wait@example.test")
    assert services.erase_refused_requests() == 1
    assert set(InviteRequest.objects.values_list("pk", flat=True)) == {recent.pk, waiting.pk}
    assert not InviteRequest.objects.filter(pk=old.pk).exists()
