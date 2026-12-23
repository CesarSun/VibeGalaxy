"""Public projects on GitHub: what is kept, what is refused, and how it slows down (E-F4.3)."""

from __future__ import annotations

import json
from typing import Any

import pytest
from django.core.cache import cache

from apps.integrations import services
from apps.integrations.services import GitHubRefused, Page, SourceSnapshot

pytestmark = pytest.mark.django_db
API = "https://api.github.com"


def repository(**over: Any) -> dict[str, Any]:
    return {
        "id": 7,
        "private": False,
        "name": "Agenda-Facil",
        "full_name": "Ana/Agenda-Facil",
        "owner": {"login": "Ana", "id": 1, "avatar_url": "https://img.example/a.png"},
        "description": "Agenda  simples\npara salões",
        "homepage": "https://agenda.example",
        "license": {"spdx_id": "MIT"},
        "stargazers_count": 128,
        "pushed_at": "2026-12-18T10:00:00Z",
        "archived": False,
        "fork": False,
    } | over


class GitHub:
    def __init__(self) -> None:
        self.answers: dict[str, tuple[int, Any]] = {}
        self.asked: list[tuple[str, str]] = []

    def fetch(self, address: str, **kwargs: Any) -> Page:
        self.asked.append((address.removeprefix(API), (kwargs.get("headers") or {}).get("If-None-Match", "")))
        status, body = self.answers.get(address.removeprefix(API), (404, {}))
        return Page(url=address, status=status, text=json.dumps(body), etag='W/"one"')


@pytest.fixture(autouse=True)
def github(monkeypatch: pytest.MonkeyPatch) -> GitHub:
    cache.clear()
    fake = GitHub()
    fake.answers["/repos/ana/agenda-facil"] = (200, repository())
    fake.answers["/repositories/7"] = (200, repository())
    fake.answers["/repositories/7/releases/latest"] = (
        200,
        {"tag_name": "v2.3", "assets": [{"name": "Agenda.EXE"}, {"name": "agenda.deb"}]},
    )
    monkeypatch.setattr("apps.integrations.fetch.fetch", fake.fetch)
    return fake


def refusal(action: Any) -> str:
    with pytest.raises(GitHubRefused) as error:
        action()
    return error.value.code


def test_only_the_allowed_facts_are_kept() -> None:
    source = services.read_github("ana", "agenda-facil")
    assert source.source_key == "github:7"
    assert source.data == {
        "id": 7,
        "owner": "Ana",
        "owner_id": 1,
        "name": "Agenda-Facil",
        "url": "https://github.com/Ana/Agenda-Facil",
        "description": "Agenda simples para salões",
        "homepage": "https://agenda.example",
        "license": "MIT",
        "stars": 128,
        "pushed_at": "2026-12-18T10:00:00Z",
        "archived": False,
        "version": "v2.3",
        "platforms": ["windows", "linux"],
        "downloads": True,
    }


def test_a_project_without_version_or_license_is_fine(github: GitHub) -> None:
    github.answers["/repos/ana/agenda-facil"] = (200, repository(license=None, homepage=None))
    del github.answers["/repositories/7/releases/latest"]
    data = services.read_github("ana", "agenda-facil").data
    assert (data["license"], data["homepage"], data["version"], data["platforms"]) == ("", "", "", [])


def test_private_missing_or_odd_names_are_refused(github: GitHub) -> None:
    assert refusal(lambda: services.read_github("ana", "secret")) == "not_found"
    github.answers["/repos/ana/mine"] = (200, repository(private=True))
    assert refusal(lambda: services.read_github("ana", "mine")) == "not_found"
    asked = len(github.asked)
    for name in ("..", "a/b", "a?b", ""):
        assert refusal(lambda name=name: services.read_github("ana", name)) == "not_found"
    assert len(github.asked) == asked
    assert not SourceSnapshot.objects.exists()


@pytest.mark.parametrize("status", [403, 429])
def test_after_too_many_requests_nobody_asks_for_a_while(github: GitHub, status: int) -> None:
    github.answers["/repos/ana/agenda-facil"] = (status, {})
    assert refusal(lambda: services.read_github("ana", "agenda-facil")) == "limit"
    assert refusal(lambda: services.list_github("ana")) == "limit"
    assert len(github.asked) == 1


def test_profile_lists_public_projects_without_copies(github: GitHub) -> None:
    path = "/users/ana/repos?type=owner&sort=pushed&per_page=30"
    github.answers[path] = (200, [repository(), repository(id=8, fork=True)])
    assert [item.name for item in services.list_github("ana")] == ["Agenda-Facil"]
    services.list_github("Ana")
    assert len(github.asked) == 1  # kept for some minutes


def test_refresh_reuses_the_answer_when_nothing_changed(github: GitHub) -> None:
    source = services.read_github("ana", "agenda-facil")
    github.answers["/repositories/7"] = (304, {})
    after = services.refresh_github(source)
    assert github.asked[-1] == ("/repositories/7", 'W/"one"')
    assert (after.status, after.data["stars"]) == ("ok", 128)


def test_refresh_keeps_old_facts_on_a_bad_day_and_notices_when_it_is_gone(github: GitHub) -> None:
    source = services.read_github("ana", "agenda-facil")
    fetched = source.fetched_at
    github.answers["/repositories/7"] = (500, {})
    source = services.refresh_github(source)
    assert (source.status, source.data["stars"], source.fetched_at) == ("stale", 128, fetched)
    del github.answers["/repositories/7"]
    assert services.refresh_github(source).status == "gone"
    assert github.asked[-1] == ("/repositories/7", "")  # after a failure it asks for everything
    github.answers["/repositories/7"] = (200, repository(stargazers_count=130))
    assert services.refresh_github(source).data["stars"] == 130


def test_a_failure_reading_the_version_keeps_the_known_one(github: GitHub) -> None:
    source = services.read_github("ana", "agenda-facil")
    github.answers["/repositories/7/releases/latest"] = (500, {})
    assert services.refresh_github(source).data["version"] == "v2.3"
