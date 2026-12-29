"""E-F4.5 part 2: showcases, counting without IP, site map (D-088)."""

# ruff: noqa: F811 - pytest fixtures imported from test_publish

from __future__ import annotations

from datetime import timedelta

import pytest
from django.test import Client
from django.utils import timezone

from apps.catalog import services as catalog
from apps.catalog import shelves
from apps.catalog.models import Product
from apps.catalog.tests.test_publish import ana, html_of, live, moderator  # noqa: F401 - fixtures
from apps.creators.models import CreatorProfile
from apps.creators.tests.test_profiles import account, client_for, named, url
from apps.discovery import services
from apps.discovery.models import ShelfResult
from apps.events import services as events
from apps.events.models import DaySecret, InteractionEvent, ProductDailyStats
from apps.identity.models import User

pytestmark = pytest.mark.django_db

BROWSER = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0) Firefox/140.0"}


def creations(judge: User, count: int, start: int = 0, **over: object) -> list[Product]:
    """One creation per creator, so the limit of 2 per creator does not hide any."""
    made = []
    for n in range(start, start + count):
        user = account(f"c{n}@example.test")
        named(user, f"Pessoa {n}", f"pessoa{n}")
        made.append(live(user, judge, f"https://app{n}.example/", name=f"App {n}", **over))
    return made


def explore_html() -> str:
    response = Client().get(url("catalog:explore"))
    assert response.status_code == 200
    return html_of(response)


# --- Rules of every showcase ---------------------------------------------------------------------


def _product(pk: int, creator: int, classification: str) -> Product:
    return Product(pk=pk, creator=CreatorProfile(pk=creator, classification=classification))


def test_two_per_creator_and_independents_first() -> None:
    items = [
        _product(1, 1, "established"),
        _product(2, 1, "established"),
        _product(3, 1, "established"),  # third of the same creator: out
        _product(4, 2, "solo"),
        _product(5, 3, "solo"),
        _product(6, 4, "startup"),
        _product(7, 5, "indie_team"),
    ]
    chosen = [p.pk for p in shelves.arrange(items, 6)]
    assert chosen == [4, 5, 1, 7, 2, 6]  # positions 1-2 of every 3 for independents
    assert [p.pk for p in shelves.arrange(items[:3], 6)] == [1, 2]  # no independent: order kept


# --- Explore ---------------------------------------------------------------------------------------


def test_launches_need_four_and_fall_back_to_thirty_days(moderator: User) -> None:
    made = creations(moderator, 3)
    assert "Launches" not in explore_html()  # never filled with too little
    made += creations(moderator, 1, start=3)
    html = explore_html()
    assert "Launches" in html
    assert "Approved in the last 14 days" in html
    assert "All creations" in html
    stored = ShelfResult.objects.get(shelf="launches", day=timezone.localdate())
    assert sorted(stored.ids) == sorted(p.pk for p in made)
    assert stored.rule_version == services.RULE
    Product.objects.update(published_at=timezone.now() - timedelta(days=20))
    services.forget()
    html = explore_html()
    assert "Launches" not in html
    assert "Recently arrived" in html


def test_discoveries_of_the_week_are_chosen_by_the_team(moderator: User) -> None:
    made = creations(moderator, 4)
    team = client_for(account("cur@example.test", "curator"))
    for product in made[:3]:
        team.post(url("catalog:featured"), {"id": product.pk, "on": "1", "what": "pick"})
    assert "Discoveries of the week" not in explore_html()
    team.post(url("catalog:featured"), {"id": made[3].pk, "on": "1", "what": "pick"})
    assert "Discoveries of the week" in explore_html()
    assert Product.objects.filter(featured_at__isnull=False).count() == 0  # the highlight is apart
    Product.objects.filter(pk=made[0].pk).update(picked_at=timezone.now() - timedelta(days=8))
    services.forget()
    assert "Discoveries of the week" not in explore_html()  # a choice lasts a week
    assert "discovery of the week" in html_of(team.get(url("catalog:featured")))


def test_a_creation_that_leaves_leaves_the_showcase_at_once(moderator: User) -> None:
    made = creations(moderator, 4)
    assert "Launches" in explore_html()
    Product.objects.filter(pk=made[0].pk).update(status=Product.Status.REMOVED)
    assert "Launches" not in explore_html()  # three left, below the minimum


# --- Page of a creation ----------------------------------------------------------------------------


def test_similar_then_more_in_the_category(ana: User, moderator: User) -> None:
    mine = live(ana, moderator, "https://gastos.example/")
    page = url("catalog:product", mine.slug)
    creations(moderator, 2)
    assert "Similar creations" not in html_of(Client().get(page))
    creations(moderator, 1, start=2)
    html = html_of(Client().get(page))
    assert "Similar creations" in html
    assert url("catalog:product", "app-2") in html
    Product.objects.exclude(pk=mine.pk).update(format="software")
    creations(moderator, 1, start=3, format="software")
    html = html_of(Client().get(page))
    assert "Similar creations" not in html
    assert "More in the category" in html


# --- Counting without IP ---------------------------------------------------------------------------


def test_a_view_counts_once_a_day_without_cookie_or_ip(ana: User, moderator: User) -> None:
    product = live(ana, moderator, "https://gastos.example/")
    html = html_of(Client().get(url("catalog:product", product.slug)))
    assert 'data-vg-event="view"' in html
    client = Client(REMOTE_ADDR="203.0.113.9")
    for _ in range(3):
        response = client.post("/e/", {"event": "view", "target": product.slug}, headers=BROWSER)
        assert response.status_code == 204
        assert not response.cookies
    note = {"event": "view", "target": product.slug}
    Client(REMOTE_ADDR="203.0.113.10").post("/e/", note, headers=BROWSER)
    Client().post("/e/", note, headers={"User-Agent": "Googlebot/2.1"})
    Client().post("/e/", note, headers={**BROWSER, "Sec-Fetch-Site": "cross-site"})
    events_found = InteractionEvent.objects.filter(type="product_view", target_id=product.pk)
    assert events_found.count() == 2  # two people; robot and other site ignored
    stored = " ".join(str(e.visitor) + str(e.props) for e in events_found)
    assert "203.0.113" not in stored
    events.add_up(events.today())
    assert ProductDailyStats.objects.get(product_id=product.pk).views == 2


def test_leaving_goes_through_go_and_counts(ana: User, moderator: User) -> None:
    product = live(ana, moderator, "https://gastos.example/")
    html = html_of(Client().get(url("catalog:product", product.slug)))
    go = f"/go/{product.slug}/"
    assert f'href="{go}"' in html
    response = Client().get(go, headers=BROWSER)
    assert response.status_code == 302
    assert response["Location"] == product.official_url
    assert "no-store" in response["Cache-Control"]
    assert InteractionEvent.objects.filter(type="outbound_click", target_id=product.pk).count() == 1
    assert Client().get(f"{go}?to=sales").status_code == 404  # no sales link
    assert Client().get("/go/does-not-exist/").status_code == 404
    events.add_up(events.today())
    assert ProductDailyStats.objects.get(product_id=product.pk).outbound_clicks == 1


def test_searches_without_results_reach_the_team(moderator: User) -> None:
    creations(moderator, 1)
    html = html_of(Client().get(url("catalog:explore"), {"q": "planilha de viagem"}))
    assert 'data-vg-event="search"' in html
    assert 'data-vg-n="0"' in html
    send = {"event": "search", "q": "Planilha de VIAGEM", "n": "0"}
    Client(REMOTE_ADDR="198.51.100.1").post("/e/", send, headers=BROWSER)
    Client(REMOTE_ADDR="198.51.100.2").post("/e/", send, headers=BROWSER)
    secret = {"event": "search", "q": "ana@mail.example 11 98765-4321", "n": "0"}
    Client(REMOTE_ADDR="198.51.100.3").post("/e/", secret, headers=BROWSER)
    missed = events.missed_searches()
    assert (missed[0].term, missed[0].people) == ("planilha de viagem", 2)
    assert all("ana@" not in m.term and "98765" not in m.term for m in missed)
    team = client_for(account("cur@example.test", "curator"))
    assert "planilha de viagem" in html_of(team.get(url("insights:searches")))
    overview = html_of(team.get(url("backoffice:overview")))
    assert "Searches with no results today" in overview
    assert client_for(account("x@example.test")).get(url("insights:searches")).status_code == 403


def test_the_key_of_a_day_is_deleted_after_it() -> None:
    events.visitor("192.0.2.1", "Firefox")
    assert DaySecret.objects.filter(day=events.today()).exists()
    events.clean_up(events.today() + timedelta(days=1))
    assert not DaySecret.objects.exists()


# --- Site map --------------------------------------------------------------------------------------


def test_beta_is_not_indexed(ana: User, moderator: User) -> None:
    live(ana, moderator, "https://gastos.example/")
    robots = Client().get("/robots.txt").content.decode()
    assert "Disallow: /" in robots
    assert "Sitemap" not in robots
    assert Client().get("/sitemap.xml").status_code == 404


def test_site_map_when_open(ana: User, moderator: User, settings: object) -> None:
    settings.SITE_INDEXABLE = True  # type: ignore[attr-defined]
    product = live(ana, moderator, "https://gastos.example/")
    robots = Client().get("/robots.txt").content.decode()
    assert "Sitemap: http://testserver/sitemap.xml" in robots
    assert "Disallow: /en/accounts/" in robots
    assert "sitemap-creations.xml" in Client().get("/sitemap.xml").content.decode()
    xml = Client().get("/sitemap-creations.xml").content.decode()
    for code in ("en", "pt-br", "es"):
        assert f"/{code}/products/{product.slug}/" in xml
    assert 'hreflang="x-default"' in xml
    assert "<lastmod>" in xml
    people = Client().get("/sitemap-people.xml").content.decode()
    assert "/en/@analima/" in people
    assert catalog.public().count() == 1


def test_the_creator_sees_visits_and_clicks_of_the_last_30_days(ana: User, moderator: User) -> None:
    product = live(ana, moderator)
    now = events.today()
    ProductDailyStats.objects.create(
        product_id=product.pk, day=now - timedelta(days=3), views=7, outbound_clicks=2
    )
    ProductDailyStats.objects.create(
        product_id=product.pk, day=now - timedelta(days=40), views=99, outbound_clicks=9
    )
    events.view(product.pk, "visitor-a")
    events.click(product.pk, "visitor-a", product.official_url)
    assert catalog.numbers([product.pk]) == {product.pk: (8, 3)}  # 40 days ago is out
    box = client_for(ana)
    assert "8 visits · 3 clicks on Open" in html_of(box.get(url("catalog:mine")))
    assert "8 visits · 3 clicks on Open" in html_of(box.get(url("catalog:detail", product.pk)))
