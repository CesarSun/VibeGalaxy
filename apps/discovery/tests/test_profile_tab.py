"""D-090: Profile as the fourth tab, the "Panel" with next steps, and account settings apart."""

# ruff: noqa: F811 - pytest fixtures imported from test_publish

from __future__ import annotations

import pytest
from django.test import Client

from apps.catalog.tests.test_publish import ana, html_of, live, moderator, ready  # noqa: F401 - fixtures
from apps.creators.tests.test_profiles import account, client_for, named, url
from apps.engagement import services as engagement
from apps.identity.models import User

pytestmark = pytest.mark.django_db


def test_profile_is_the_fourth_tab_everywhere() -> None:
    html = html_of(Client().get(url("catalog:explore")))
    nav = html[html.index('class="vg-nav"') : html.index("</nav>")]
    assert nav.count("<a ") == 4
    assert url("identity:account") in nav
    assert "data-vg-signin" in html  # hidden by the page script once it knows you are signed in


def test_new_account_sees_what_to_do(client: Client) -> None:
    person = client_for(account("nova@example.test"))
    html = html_of(person.get(url("identity:account")))
    assert 'aria-current="page"><span class="vg-dot vg-dot--perfil"' in html
    assert "What to do now" in html
    assert "Complete your profile" in html
    assert "Publish your first creation" in html
    assert url("creators:welcome") in html
    assert url("identity:settings") in html
    assert "Download my data" not in html  # moved to the settings


def test_panel_shows_works_with_their_state(ana: User, moderator: User) -> None:
    live(ana, moderator, name="No ar")
    waiting = ready(ana, "https://rascunho.example/", name="Rascunho")
    bia = account("b@example.test")
    named(bia, "Bia", "bia")
    other = live(bia, moderator, "https://outra.example/")
    engagement.toggle_saved(ana, other)
    html = html_of(client_for(ana).get(url("identity:account")))
    assert "No ar" in html
    assert "Rascunho" in html
    assert "Published" in html
    assert str(waiting.get_status_display()) in html
    assert url("catalog:mine") in html
    assert "Ana Lima" in html
    assert "@analima" in html
    assert url("creators:edit") in html


def test_settings_list_every_subject(ana: User) -> None:
    html = html_of(client_for(ana).get(url("identity:settings")))
    for name in (
        "account_email",
        "account_change_password",
        "usersessions_list",
        "identity:export",
        "identity:delete",
    ):
        assert url(name) in html, name
    assert "No open session" in html or "open session" in html
    assert Client().get(url("identity:settings"))["Location"].startswith(url("account_login"))


def test_allauth_pages_point_to_the_settings(ana: User) -> None:
    html = html_of(client_for(ana).get(url("account_change_password")))
    assert url("identity:settings") in html
    assert 'aria-current="page"><span class="vg-dot vg-dot--perfil"' in html
