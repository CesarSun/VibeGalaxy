"""E-F4.8: saving a creation, recommending it (with moderation), the profile tabs, "Your space"."""

# ruff: noqa: F811 - pytest fixtures imported from test_publish

from __future__ import annotations

import pytest
from django.test import Client

from apps.catalog.models import Product
from apps.catalog.tests.test_publish import ana, html_of, live, moderator  # noqa: F401 - fixtures
from apps.creators.models import CreatorProfile
from apps.creators.tests.test_profiles import account, client_for, named, url
from apps.engagement import services
from apps.engagement.models import Recommendation
from apps.identity.models import Level, User
from apps.moderation import services as moderation
from apps.moderation.models import ModerationCase

pytestmark = pytest.mark.django_db
FETCH = {"X-Requested-With": "fetch"}
GOOD = "Uso todo dia para organizar as contas da casa."


def reader(email: str = "bia@example.test", handle: str = "bia", level: str = Level.STANDARD) -> User:
    user = account(email)
    named(user, "Bia Souza", handle)
    User.objects.filter(pk=user.pk).update(level=level)
    user.refresh_from_db()
    return user


@pytest.fixture
def work(ana: User, moderator: User) -> Product:
    return live(ana, moderator)


def test_save_toggles_with_and_without_script(work: Product) -> None:
    person = client_for(reader())
    address = url("engagement:save", work.slug)
    assert person.post(address, headers=FETCH).json() == {"on": True}
    assert person.get("/me/", {"save": str(work.slug)}).json()["saved"] == [work.slug]
    assert work.name in html_of(person.get(url("identity:account")))  # "Saved" block
    assert person.post(address)["Location"] == url("catalog:product", work.slug)
    assert person.get("/me/", {"save": str(work.slug)}).json()["saved"] == []
    assert Client().post(address)["Location"].startswith(url("account_login"))


def test_card_has_the_heart(ana: User, moderator: User, work: Product) -> None:
    live(ana, moderator, "https://outro.example/")  # the first becomes the highlight, without a heart
    html = html_of(Client().get(url("catalog:explore")))
    assert 'data-vg-toggle="save"' in html
    assert "/save/" in html


def test_recommend_publishes_and_shows(work: Product) -> None:
    person = client_for(reader())
    answer = person.post(url("engagement:recommend", work.slug), {"text": GOOD}, headers=FETCH).json()
    assert (answer["ok"], answer["status"]) == (True, "published")
    page = html_of(Client().get(url("catalog:product", work.slug)))
    assert "Who recommends it" in page
    assert GOOD in page
    assert "@bia" in page
    mine = person.get("/me/", {"recommend": str(work.slug)}).json()
    assert mine["recommendation"] == {"text": GOOD, "status": "published"}
    profile = html_of(Client().get(url("creators:profile", "bia"), {"tab": "recommendations"}))
    assert GOOD in profile
    assert work.name in profile


def test_recommend_refusals(ana: User, work: Product) -> None:
    with pytest.raises(services.EngagementRefused) as error:
        services.recommend(ana, work, GOOD)
    assert error.value.code == "own"
    with pytest.raises(services.EngagementRefused) as error:
        services.recommend(reader(), work, "curto")
    assert error.value.code == "length"
    answer = client_for(reader("c@example.test", "carla")).post(
        url("engagement:recommend", work.slug), {"text": "x"}, headers=FETCH
    )
    assert answer.status_code == 422
    assert not answer.json()["ok"]


def test_new_account_waits_for_the_team(work: Product, moderator: User) -> None:
    newbie = reader("n@example.test", "novata", Level.NEW)
    rec = services.recommend(newbie, work, GOOD)
    assert rec.status == Recommendation.Status.PENDING
    assert GOOD not in html_of(Client().get(url("catalog:product", work.slug)))
    case = moderation.queue().get(target_type=services.TARGET, target_id=rec.pk)
    assert case.kind == ModerationCase.Kind.RECOMMENDATION
    assert GOOD in html_of(client_for(moderator).get(url("moderation:queue") + f"?id={case.pk}"))
    moderation.decide(case, ModerationCase.Decision.APPROVE, "meets_rules", actor_id=moderator.pk)
    rec.refresh_from_db()
    assert rec.status == Recommendation.Status.PUBLISHED
    assert GOOD in html_of(Client().get(url("catalog:product", work.slug)))


def test_withdraw_closes_the_case(work: Product) -> None:
    newbie = reader("n@example.test", "novata", Level.NEW)
    services.recommend(newbie, work, GOOD)
    client_for(newbie).post(url("engagement:recommend", work.slug), {"action": "withdraw"})
    assert not Recommendation.objects.exists()
    assert not moderation.queue().filter(target_type=services.TARGET).exists()


def test_trending_needs_three_creations(ana: User, moderator: User) -> None:
    works = [live(ana, moderator, f"https://t{n}.example/") for n in range(3)]
    people = [reader(f"r{n}@example.test", f"rr{n}") for n in range(2)]
    services.recommend(people[0], works[0], GOOD)
    services.recommend(people[1], works[0], GOOD)
    services.recommend(people[0], works[1], GOOD)
    assert services.trending()[0] == "latest"
    services.recommend(people[1], works[2], GOOD)
    kind, posts = services.trending()
    assert kind == "trending"
    assert posts[0].item is not None
    assert posts[0].item["slug"] == works[0].slug  # the most recommended comes first


def test_export_and_forget(work: Product) -> None:
    person = reader()
    services.toggle_saved(person, work)
    services.recommend(person, work, GOOD)
    data = services.export(person)
    assert data["saved"] == [work.slug]
    assert data["recommendations"][0]["text"] == GOOD
    services.forget(person.pk)
    assert services.export(person) == {"saved": [], "recommendations": []}


def test_featured_work_is_chosen_in_edit_profile(ana: User, moderator: User) -> None:
    first = live(ana, moderator, "https://um.example/", name="Primeira")
    live(ana, moderator, "https://dois.example/", name="Segunda")
    editor = client_for(ana)
    assert 'id="featured"' in html_of(editor.get(url("creators:edit")))
    editor.post(url("creators:edit"), {"action": "featured", "featured": first.pk})
    profile = CreatorProfile.objects.get(handle="analima")
    assert profile.featured_work_id == first.pk
    html = html_of(Client().get(url("creators:profile", "analima")))
    assert html.index("Primeira") < html.index("Segunda")


def test_state_for_visitors() -> None:
    assert Client().get("/me/").json() == {"signed_in": False}
