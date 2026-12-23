"""E-F4.2 part 3 (D-081 item 6): the "verified site" badge next to the links of a profile.

Lives here because the catalogue is what opens outside pages for the profiles.
"""

from __future__ import annotations

from typing import Any
from urllib.parse import urlencode

import pytest
from django.core.cache import cache
from django.test import Client

from apps.creators import services, teams
from apps.creators.models import CreatorProfile, DomainVerification
from apps.creators.tests.test_profiles import client_for, url
from apps.creators.tests.test_teams import person, refusal, text
from apps.identity.models import User
from apps.integrations.services import FetchRefused, Page

pytestmark = pytest.mark.django_db
LINKS = ("https://ana.example/portfolio", "https://github.com/ana", "https://ana.itch.io")


@pytest.fixture(autouse=True)
def _fresh_limits() -> None:
    cache.clear()


@pytest.fixture
def ana() -> User:
    return person("analima", "Ana Lima")


@pytest.fixture
def web(monkeypatch: pytest.MonkeyPatch) -> dict[str, str | FetchRefused]:
    """The outside world: no test here ever opens a real page."""
    pages: dict[str, str | FetchRefused] = {}

    def fetch(address: str, **kwargs: Any) -> Page:
        found = pages.get(address)
        if isinstance(found, FetchRefused):
            raise found
        return Page(url=address, status=200 if found is not None else 404, text=found or "")

    monkeypatch.setattr("apps.integrations.services.fetch", fetch)
    return pages


def with_links(profile: CreatorProfile, actor: User, *links: str) -> CreatorProfile:
    changes = services.ProfileChanges(profile.display_name, profile.handle or "", links=links)
    return services.update_profile(profile, changes, actor=actor)


def head(code: str) -> str:
    return f'<html><head><meta name="vibegalaxy" content="{code}"></head><body></body></html>'


def test_the_badge_comes_and_goes(ana: User, web: dict[str, Any], client: Client) -> None:
    profile = with_links(services.ensure_personal_profile(ana), ana, *LINKS)
    mine = client_for(ana)
    page = f"{url('creators:site')}?{urlencode({'url': LINKS[0]})}"
    edit = text(mine.get(url("creators:edit")))
    assert edit.count(url("creators:site")) == 1  # platforms have no button
    site = services.site_of(profile, LINKS[0])
    assert site is not None
    assert site.code in text(mine.get(page))
    web[LINKS[0]] = ""
    web["https://ana.example/"] = f"<html><head></head><body>{head(site.code)}</body></html>"
    assert "find the code" in text(mine.post(page))
    assert not DomainVerification.objects.exists()
    web["https://ana.example/"] = head(site.code)
    assert mine.post(page).status_code == 302
    assert DomainVerification.objects.get().target == "ana.example"
    public = url("creators:profile", "analima")
    assert text(client.get(public)).count("verified site") == 1
    assert "Remove the badge?" in text(mine.get(page))
    mine.post(page, {"action": "remove"})
    assert "verified site" not in text(client.get(public))
    assert services.site_of(profile, LINKS[0]).code == site.code  # type: ignore[union-attr]


def test_a_page_never_proves_the_whole_site(ana: User, web: dict[str, Any]) -> None:
    profile = with_links(
        services.ensure_personal_profile(ana),
        ana,
        LINKS[0],
        "https://ana.example/other",
        "https://b.ana.example",
    )
    sites = [services.site_of(profile, link["url"]) for link in profile.links]
    assert sites[0] is not None
    web[LINKS[0]] = head(sites[0].code)
    services.verify_site(profile, LINKS[0], actor=ana)
    after = [services.site_of(profile, link["url"]) for link in profile.links]
    assert [s is not None and s.verified_at is not None for s in after] == [True, False, False]


def test_each_profile_has_its_own_code(ana: User, web: dict[str, Any]) -> None:
    rui, team = person("ruialves"), teams.create(ana, "Pixel", "pixel")
    mine = with_links(services.ensure_personal_profile(ana), ana, LINKS[0])
    theirs = with_links(services.ensure_personal_profile(rui), rui, LINKS[0])
    ours = with_links(team, ana, LINKS[0])
    codes = {services.site_of(p, LINKS[0]).code for p in (mine, theirs, ours)}  # type: ignore[union-attr]
    assert len(codes) == 3
    web["https://ana.example/"] = head(services.site_of(mine, LINKS[0]).code)  # type: ignore[union-attr]
    web[LINKS[0]] = ""
    assert refusal(lambda: services.verify_site(theirs, LINKS[0], actor=rui)) == "proof_not_found"
    assert refusal(lambda: services.verify_site(mine, LINKS[0], actor=rui)) == "forbidden"


def test_only_saved_links_of_ones_own_site(ana: User, web: dict[str, Any]) -> None:
    profile = with_links(services.ensure_personal_profile(ana), ana, *LINKS)
    client = client_for(ana)
    for address in (LINKS[1], LINKS[2], "https://other.example", ""):
        assert client.get(url("creators:site"), {"url": address}).status_code == 404
    web["https://ana.example/"] = FetchRefused("other_site")
    web[LINKS[0]] = FetchRefused("other_site")
    assert refusal(lambda: services.verify_site(profile, LINKS[0], actor=ana)) == "proof_other_site"


def test_checks_have_a_limit(ana: User, web: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("apps.catalog.services.CHECKS_PER_HOUR", 1)
    profile = with_links(services.ensure_personal_profile(ana), ana, LINKS[0])
    assert refusal(lambda: services.verify_site(profile, LINKS[0], actor=ana)) == "proof_unreachable"
    assert refusal(lambda: services.verify_site(profile, LINKS[0], actor=ana)) == "slow_down"
