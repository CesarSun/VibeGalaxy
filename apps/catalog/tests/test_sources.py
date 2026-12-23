"""E-F4.3 (D-085): drafts filled from GitHub, the path to publishing, and the hourly check."""

from __future__ import annotations

import json
from datetime import timedelta
from typing import Any

import pytest
from django.core.cache import cache
from django.utils import timezone

from apps.catalog import services, sources
from apps.catalog.models import Product
from apps.catalog.tests.test_publish import (
    Web,
    ana,
    changes,
    decide,
    html_of,
    moderator,
    refusal,
)
from apps.creators.tests.test_profiles import account, client_for, named, url
from apps.identity.models import User
from apps.integrations.services import SourceSnapshot
from apps.integrations.tests.test_github import API, repository
from apps.moderation import services as moderation

__all__ = ["ana", "moderator"]
pytestmark = pytest.mark.django_db
LINK = "https://github.com/ana/agenda-facil"
SITE = "https://agenda.example"
RELEASE = {"tag_name": "v2.3", "assets": [{"name": "agenda.exe"}]}


class World(Web):
    """Ordinary pages and GitHub's answers (`None` = 404)."""

    def repo(self, **over: Any) -> None:
        body = json.dumps(repository(**over))
        self.pages |= {f"{API}/repos/ana/agenda-facil": body, f"{API}/repositories/7": body}


@pytest.fixture(autouse=True)
def web(monkeypatch: pytest.MonkeyPatch) -> World:
    cache.clear()
    fake = World()
    fake.repo()
    fake.pages |= {f"{API}/repositories/7/releases/latest": json.dumps(RELEASE), SITE: "<head></head>"}
    monkeypatch.setattr("apps.integrations.services.fetch", fake.fetch)
    monkeypatch.setattr("apps.integrations.fetch.fetch", fake.fetch)
    return fake


def publish(user: User, judge: User) -> Product:
    product, _created, _note = sources.begin(user, LINK, mine=True)
    product = services.save_draft(product, changes(product, format="software"), actor=user)
    services.ask_proof_review(product, "page_code", "", actor=user)
    services.submit(product, actor=user)
    decide(product, judge)
    return product


# --- Filling the draft ---------------------------------------------------------------------------


def test_draft_starts_filled_but_never_with_the_description(ana: User) -> None:
    page = client_for(ana)
    page.post(url("catalog:start"), {"link": LINK, "mine": "yes", "money": "wants"})
    product = Product.objects.get()
    assert (product.name, product.official_url, product.platforms) == ("Agenda Facil", SITE, ["windows"])
    assert (product.open_source, product.price_model, product.link_ok) == ("yes", "unknown", True)
    assert product.imported == ["name", "platforms", "open_source", "extra_links", "link"]
    text = services.original(product)
    assert (text.tagline, text.description) == ("", "")
    html = html_of(page.get(url("catalog:draft", product.pk)))
    assert "from GitHub" in html
    assert "Agenda simples para salões" in html  # quoted, with its origin
    assert "Use as my line" in html


def test_saving_takes_the_marks_away_and_the_link_may_go_back(ana: User) -> None:
    product, _created, note = sources.begin(ana, LINK, mine=True)
    assert note == ""
    data = {"lead": "https://github.com/Ana/Agenda-Facil", "link": SITE, "name": "Agenda", "action": "save"}
    client_for(ana).post(url("catalog:draft", product.pk), data)
    product.refresh_from_db()
    assert (product.official_host, product.imported) == ("github.com", [])
    assert product.source is not None
    assert product.name == "Agenda"
    # Another address has nothing to do with the project: its facts leave.
    data |= {"lead": "other", "link": "https://other.example"}
    client_for(ana).post(url("catalog:draft", product.pk), data)
    product.refresh_from_db()
    assert (product.official_host, product.source_id) == ("other.example", None)


def test_clear_takes_back_only_what_came_from_github(ana: User) -> None:
    product, _created, _note = sources.begin(ana, LINK, mine=True)
    client_for(ana).post(url("catalog:clear_import", product.pk))
    product.refresh_from_db()
    assert (product.name, product.platforms, product.open_source) == ("", [], "unknown")
    assert (product.official_host, product.source, product.imported) == ("github.com", None, [])
    assert not product.links.filter(role="extra").exists()


def test_community_page_gets_the_credit_and_no_shortcut_for_the_text(ana: User) -> None:
    ana.level = "standard"
    ana.save()
    product, _created, _note = sources.begin(ana, LINK, mine=False)
    assert product.creator_credit == "Ana"
    html = html_of(client_for(ana).get(url("catalog:draft", product.pk)))
    assert "Use as my line" not in html


def test_a_private_project_still_gets_a_draft_and_a_clear_warning(ana: User, web: World) -> None:
    link = "https://github.com/ana/secret"
    page = client_for(ana)
    page.post(url("catalog:start"), {"link": link, "mine": "yes"})
    product = Product.objects.get()
    assert (product.source, product.link_ok, product.name) == (None, False, "secret")
    draft = url("catalog:draft", product.pk)
    assert "doesn&#x27;t exist or is private" in html_of(page.get(draft)).replace("&#39;", "&#x27;")
    # Made public: the same button now works, and keeps what the person already wrote.
    web.pages[f"{API}/repos/ana/secret"] = json.dumps(repository(name="secret", homepage=""))
    page.post(draft, {"link": link, "name": "Mine", "action": "github"})
    product.refresh_from_db()
    assert product.source is not None
    assert (product.name, product.link_ok) == ("Mine", True)


def test_site_already_used_by_another_creation_keeps_github_as_the_address(
    ana: User, moderator: User, web: World
) -> None:
    publish(ana, moderator)
    web.pages[f"{API}/repos/ana/other"] = json.dumps(repository(id=9, full_name="Ana/other", name="other"))
    product, _created, _note = sources.begin(ana, "https://github.com/ana/other", mine=True)
    assert product.official_host == "github.com"


def test_the_same_project_is_recognised_under_another_name(ana: User, moderator: User, web: World) -> None:
    live = publish(ana, moderator)
    web.pages[f"{API}/repos/bia/novo"] = json.dumps(repository(full_name="bia/novo", homepage=""))
    bia = client_for(account("bia@example.test"))
    html = html_of(bia.post(url("catalog:start"), {"link": "https://github.com/bia/novo", "mine": "yes"}))
    assert url("catalog:product", live.slug) in html
    assert Product.objects.count() == 1  # no draft left behind


# --- A whole profile --------------------------------------------------------------------------------


def test_pasting_a_profile_lists_projects_to_pick_one(ana: User, moderator: User, web: World) -> None:
    live = publish(ana, moderator)
    answer = [repository(), repository(id=8, name="estoque", full_name="Ana/estoque")]
    web.pages[f"{API}/users/ana/repos?type=owner&sort=pushed&per_page=30"] = json.dumps(answer)
    page = client_for(ana)
    html = html_of(
        page.post(url("catalog:start"), {"link": "github.com/ana", "mine": "yes", "money": "wants"})
    )
    assert 'value="https://github.com/Ana/estoque"' in html
    assert url("catalog:product", live.slug) in html
    assert 'value="https://github.com/Ana/Agenda-Facil"' not in html
    assert Product.objects.count() == 1
    html = html_of(page.post(url("catalog:start"), {"link": "github.com/nobody", "mine": "yes"}))
    assert "no public project" in html


# --- The path to publishing ----------------------------------------------------------------------------


def test_save_and_continue_leads_step_by_step_until_sending(web: World) -> None:
    rui = account("rui@example.test")
    page = client_for(rui)
    page.post(url("catalog:start"), {"link": "https://a.example", "mine": "yes"})
    product = Product.objects.get()
    draft, go = url("catalog:draft", product.pk), url("catalog:next", product.pk)
    need = changes(product).needs[0]
    data = {"link": "https://a.example", "name": "A", "format": "software", "needs": need, "action": "next"}
    assert page.post(draft, data)["Location"] == go
    assert page.get(go)["Location"] == f"{draft}#f-tagline"
    page.post(draft, data | {"tagline": "One line", "description": "Long enough for people. " * 3})
    welcome = page.get(go)["Location"]
    assert welcome.startswith(url("creators:welcome"))
    answer = page.post(welcome, {"display_name": "Rui", "handle": "rui_faz", "action": "save"})
    assert answer["Location"] == go
    assert page.get(go)["Location"] == url("catalog:proof", product.pk)  # the badge, offered once
    assert f'href="{draft}#send"' in html_of(page.get(url("catalog:proof", product.pk)))  # skip
    answer = page.post(url("catalog:proof", product.pk), {"method": "page_code"})
    assert answer["Location"] == go
    assert page.get(go)["Location"] == f"{draft}#send"
    assert 'value="send"' in html_of(page.get(draft))


def test_profile_never_sends_people_to_another_site() -> None:
    page = client_for(account("eva@example.test"))
    welcome = url("creators:welcome") + "?next=https://evil.example/"
    answer = page.post(welcome, {"display_name": "Eva", "handle": "eva_faz", "action": "save"})
    assert answer["Location"] == url("identity:account")


# --- Public page and the hourly check -------------------------------------------------------------------


def old(**ago: int) -> None:
    SourceSnapshot.objects.update(checked_at=timezone.now() - timedelta(**ago))


def test_page_shows_the_kept_facts_without_asking_github(
    ana: User, moderator: User, web: World, client: Any
) -> None:
    product = publish(ana, moderator)
    asked = len(web.asked)
    html = html_of(client.get(url("catalog:product", product.slug)))
    assert "Project on GitHub" in html
    assert "128" in html
    assert "Made by Ana on GitHub" in html
    assert "Agenda simples para salões" not in html
    assert len(web.asked) == asked


def test_active_projects_daily_and_quiet_ones_weekly(ana: User, moderator: User, web: World) -> None:
    publish(ana, moderator)
    assert sources.refresh_due() == 0
    web.repo(pushed_at=timezone.now().isoformat())
    old(days=8)
    assert sources.refresh_due() == 1
    old(days=1)
    assert sources.refresh_due() == 1
    web.repo(pushed_at="2020-01-01T00:00:00Z")
    old(days=8)
    assert sources.refresh_due() == 1
    old(days=2)
    assert sources.refresh_due() == 0


def test_a_project_that_disappears_leaves_the_page_and_reaches_the_team(
    ana: User, moderator: User, web: World, client: Any
) -> None:
    product = publish(ana, moderator)
    del web.pages[f"{API}/repositories/7"]
    for _again in range(2):
        old(days=8)
        sources.refresh_due()
    assert "Project on GitHub" not in html_of(client.get(url("catalog:product", product.slug)))
    case = moderation.queue().get()  # one notice, not one per check
    page = client_for(moderator)
    html = html_of(page.get(url("moderation:queue") + f"?id={case.pk}"))
    assert "left GitHub" in html
    moderation.decide(case, "approve", "incomplete", actor_id=moderator.pk)
    product.refresh_from_db()
    assert product.status == "published"


def test_a_new_name_is_followed_and_a_new_owner_is_told_to_the_team(
    ana: User, moderator: User, web: World
) -> None:
    web.repo(homepage="")
    product = publish(ana, moderator)
    assert product.official_url_normalized == "github.com/ana/agenda-facil"
    owner = {"login": "bia", "id": 2}
    web.repo(homepage="", full_name="bia/agenda", name="agenda", owner=owner)
    old(days=8)
    sources.refresh_due()
    product.refresh_from_db()
    assert product.official_url == "https://github.com/bia/agenda"
    assert product.links.get(role="primary").url == product.official_url
    assert moderation.queue().get().checks == {"source": "owner"}


def test_unused_facts_are_erased(ana: User) -> None:
    product, _created, _note = sources.begin(ana, LINK, mine=True)
    services.delete_draft(product, actor=ana)
    SourceSnapshot.objects.update(created_at=timezone.now() - timedelta(days=31))
    sources.refresh_due()
    assert not SourceSnapshot.objects.exists()


def test_refused_choices_never_reach_github(ana: User, web: World) -> None:
    assert refusal(lambda: sources.begin(ana, LINK, mine=False)) == "level"
    assert web.asked == []
    assert named(ana).handle
