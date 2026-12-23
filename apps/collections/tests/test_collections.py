"""E-F4.8: Collections tab (Magazine), a collection (Playlist), the team's editing, following."""

# ruff: noqa: F811 - pytest fixtures imported from test_publish

from __future__ import annotations

import pytest
from django.test import Client

from apps.catalog.models import Product
from apps.catalog.tests.test_publish import ana, html_of, live, moderator  # noqa: F401 - fixtures
from apps.collections import services
from apps.collections.models import Collection
from apps.creators.tests.test_profiles import account, client_for, named, url
from apps.identity.models import User

pytestmark = pytest.mark.django_db


@pytest.fixture
def team() -> User:
    return account("cur@example.test", "curator")


@pytest.fixture
def works(moderator: User) -> list[Product]:
    made = []
    for n in range(3):
        user = account(f"c{n}@example.test")
        named(user, f"Pessoa {n}", f"pessoa{n}")
        made.append(live(user, moderator, f"https://app{n}.example/", name=f"App {n}"))
    return made


def test_empty_tab_says_so() -> None:
    html = html_of(Client().get(url("collections:index")))
    assert "No collections yet" in html
    assert url("collections:index") in html  # the menu leads here now


def test_team_builds_publishes_and_features(team: User, works: list[Product]) -> None:
    editor = client_for(team)
    response = editor.post(url("collections:manage"), {"title": "Para começar", "description": "Boas"})
    collection = Collection.objects.get()
    assert response["Location"] == url("collections:edit", collection.slug)
    edit = url("collections:edit", collection.slug)
    assert "App 1" in html_of(editor.get(edit, {"q": "App 1"}))
    editor.post(edit, {"action": "published"})
    collection.refresh_from_db()
    assert collection.status == "draft"  # nothing to show yet
    for product in works:
        editor.post(edit, {"action": "add", "product": product.pk, "note": f"por causa de {product.name}"})
    first = collection.items.order_by("position").first()
    assert first is not None
    editor.post(edit, {"action": "down", "item": first.pk})
    assert [i.product.name for i in collection.items.order_by("position")] == ["App 1", "App 0", "App 2"]
    editor.post(edit, {"action": "published"})
    editor.post(edit, {"action": "feature"})
    collection.refresh_from_db()
    assert (collection.status, collection.is_featured) == ("published", True)
    page = html_of(Client().get(url("collections:page", collection.slug)))
    assert page.index("App 1") < page.index("App 0")
    assert "por causa de App 1" in page
    tab = html_of(Client().get(url("collections:index")))
    assert "Featured collection" in tab
    assert "Para começar" in tab


def test_only_live_creations_show(team: User, works: list[Product]) -> None:
    collection = services.create(team, "Lista")
    for product in works:
        services.add(collection, team, product)
    services.set_status(collection, team, "published")
    Product.objects.filter(pk=works[0].pk).update(status=Product.Status.REMOVED)
    html = html_of(Client().get(url("collections:page", collection.slug)))
    assert "App 0" not in html
    assert "2 items" in html


def test_cover_has_four_at_most(team: User, moderator: User) -> None:
    collection = services.create(team, "Capa")
    items = []
    for n in range(5):
        user = account(f"k{n}@example.test")
        named(user, f"K {n}", f"kk{n}")
        items.append(services.add(collection, team, live(user, moderator, f"https://k{n}.example/")))
    for item in items[:4]:
        services.edit_item(collection, team, item.pk, "", True)
    with pytest.raises(services.CollectionRefused) as error:
        services.edit_item(collection, team, items[4].pk, "", True)
    assert error.value.code == "covers"


def test_only_the_team_edits(ana: User, team: User, works: list[Product]) -> None:
    collection = services.create(team, "Lista")
    assert client_for(ana).get(url("collections:manage")).status_code == 403
    assert client_for(ana).get(url("collections:edit", collection.slug)).status_code == 403
    assert client_for(ana).get(url("collections:add_to", works[0].slug)).status_code == 403
    assert Client().get(url("collections:page", collection.slug)).status_code == 404  # draft
    with pytest.raises(services.CollectionRefused):
        services.create(ana, "Minha")


def test_add_from_the_page_of_a_creation(team: User, works: list[Product]) -> None:
    collection = services.create(team, "Lista")
    editor = client_for(team)
    page = html_of(Client().get(url("catalog:product", works[0].slug)))
    assert url("collections:add_to", works[0].slug) in page
    assert "data-vg-team hidden" in page  # shown only to the team, after the page opens
    editor.post(url("collections:add_to", works[0].slug), {"collection": collection.pk, "note": "boa"})
    assert collection.items.get().note == "boa"


def test_follow_is_private_and_counted(ana: User, team: User, works: list[Product]) -> None:
    collection = services.create(team, "Lista")
    services.add(collection, team, works[0])
    services.set_status(collection, team, "published")
    follow = url("collections:follow", collection.slug)
    assert Client().get(follow)["Location"].startswith(url("account_login"))
    reader = client_for(ana)
    answer = reader.post(follow, headers={"X-Requested-With": "fetch"}).json()
    assert answer == {"on": True, "followers": 1}
    assert reader.get("/me/", {"follow": collection.slug}).json()["following"] == [collection.slug]
    assert "1 follower" in html_of(Client().get(url("collections:page", collection.slug)))
    assert "Lista" in html_of(reader.get(url("identity:account")))  # "Collections I follow"
    reader.post(follow)  # without the script: plain form, back to the collection
    assert services.followers(collection) == 0


def test_view_modes_appear_with_eight(team: User, works: list[Product]) -> None:
    for n in range(8):
        collection = services.create(team, f"Lista {n}")
        services.add(collection, team, works[n % 3])
        services.set_status(collection, team, "published")
    html = html_of(Client().get(url("collections:index"), {"view": "list"}))
    assert "Compact" in html
    assert 'class="vg-rows"' in html
    Collection.objects.filter(pk=Collection.objects.order_by("pk").values("pk")[:1]).delete()
    assert "Compact" not in html_of(Client().get(url("collections:index")))


def test_public_pages_are_cacheable(team: User, works: list[Product]) -> None:
    collection = services.create(team, "Lista")
    services.add(collection, team, works[0])
    services.set_status(collection, team, "published")
    for address in (url("collections:index"), url("collections:page", collection.slug)):
        response = Client().get(address)
        assert "public" in response["Cache-Control"]
        assert not response.cookies
