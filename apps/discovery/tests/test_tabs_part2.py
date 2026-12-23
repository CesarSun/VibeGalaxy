"""D-090, part 2: Explore with the filter column and "Most recommended"; Creators "Featured + grid"."""

# ruff: noqa: F811 - pytest fixtures imported from test_publish

from __future__ import annotations

import pytest
from django.core.cache import cache
from django.test import Client

from apps.catalog.models import Product
from apps.catalog.tests.test_publish import ana, html_of, live, moderator  # noqa: F401 - fixtures
from apps.creators.models import CreatorProfile
from apps.creators.tests.test_profiles import account, client_for, named, url
from apps.engagement import services as engagement
from apps.identity.models import Level, User

pytestmark = pytest.mark.django_db
WHY = "Uso toda semana e recomendo muito."


@pytest.fixture(autouse=True)
def _fresh_cache() -> None:
    cache.clear()


def reader(n: int) -> User:
    user = account(f"r{n}@example.test")
    named(user, f"Leitora {n}", f"leitora{n}")
    User.objects.filter(pk=user.pk).update(level=Level.STANDARD)
    user.refresh_from_db()
    return user


def maker(n: int, moderator: User, **over: object) -> Product:
    user = account(f"m{n}@example.test")
    named(user, f"Pessoa {n}", f"pessoa{n}")
    return live(user, moderator, f"https://m{n}.example/", name=f"Obra {n}", **over)


def test_explore_has_the_filter_column(moderator: User) -> None:
    maker(0, moderator)
    html = html_of(Client().get(url("catalog:explore")))
    assert 'id="filters"' in html
    for label in ("Works in the browser", "Recommended by the community", "Platform", "What do you need?"):
        assert label in html, label
    assert "Order: Newest" in html
    assert 'href="#filters"' in html  # the button that opens the column on a phone


def test_platform_filter(moderator: User) -> None:
    maker(0, moderator, platforms=("android",))
    maker(1, moderator, platforms=("windows",))
    html = html_of(Client().get(url("catalog:explore"), {"platform": "android"}))
    assert "Obra 0" in html
    assert "Obra 1" not in html
    assert 'aria-current="true">Android' in html


def test_most_recommended_and_its_filter(moderator: User) -> None:
    first, second, third = (maker(n, moderator) for n in range(3))
    people = [reader(n) for n in range(3)]
    for person in people:
        engagement.recommend(person, second, WHY)
    engagement.recommend(people[0], first, WHY)
    html = html_of(Client().get(url("catalog:explore")))
    block = html[html.index("Most recommended") :]
    assert block.index("Obra 1") < block.index("Obra 0")
    assert "3 recommendations" in block
    found = html_of(Client().get(url("catalog:explore"), {"recommended": "1"}))
    assert "Obra 0" in found
    assert "Obra 1" in found
    grid = found[found.index('id="grid-title"') :]
    assert third.name not in grid


def test_creators_featured_by_the_team(moderator: User) -> None:
    for n in range(2):
        maker(n, moderator)
    star = CreatorProfile.objects.get(handle="pessoa0")
    automatic = html_of(Client().get(url("creators:directory")))
    assert "Featured creator" in automatic  # without a choice, an independent with recent work
    team = client_for(account("cur@example.test", "curator"))
    assert "Featured creator" in html_of(team.get(url("catalog:featured")))
    team.post(
        url("catalog:featured"), {"what": "creator", "id": star.pk, "on": "1", "note": "Faz obras ótimas."}
    )
    cache.clear()
    html = html_of(Client().get(url("creators:directory")))
    top = html[html.index("vg-star") : html.index("vg-explore-bar")]
    assert "Pessoa 0" in top
    assert "Faz obras ótimas." in top
    assert "Obra 0" in top
    team.post(url("catalog:featured"), {"what": "creator", "id": star.pk, "on": "0"})
    star.refresh_from_db()
    assert star.featured_at is None


def test_creators_by_what_they_make(moderator: User) -> None:
    maker(0, moderator, format="game")
    maker(1, moderator)
    html = html_of(Client().get(url("creators:directory"), {"makes": "game"}))
    grid = html[html.index('class="vg-grid"') :]
    assert "Pessoa 0" in grid
    assert "Pessoa 1" not in grid
    assert "makes: Game" in grid
    assert 'class="vg-minis"' in grid
