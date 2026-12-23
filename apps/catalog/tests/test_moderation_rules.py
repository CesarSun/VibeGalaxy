"""E-F4.4: queue limit, automatic quarantine, blocked words and sites, numbers (D-087)."""

# ruff: noqa: F811 - pytest fixtures imported from test_publish

from __future__ import annotations

from typing import Any

import pytest
from django.core.cache import cache
from django.test import Client

from apps.catalog import requests, services
from apps.catalog.models import Product
from apps.catalog.tests.test_publish import (  # noqa: F401 - fixtures
    ana,
    changes,
    decide,
    html_of,
    live,
    moderator,
    ready,
    refusal,
    web,
)
from apps.creators.tests.test_profiles import account, client_for, url
from apps.identity.models import Level, User
from apps.moderation import services as moderation
from apps.moderation.models import BlockedEntry
from apps.notifications.models import EmailOutbox

pytestmark = pytest.mark.django_db
Capture = Any


@pytest.fixture(autouse=True)
def _fresh_cache() -> None:
    cache.clear()


def status(product: Product) -> str:
    product.refresh_from_db()
    return product.status


def warn(product: Product, n: int, **over: Any) -> None:
    data: dict[str, Any] = {"email": f"p{n}@example.test", "ip": f"203.0.113.{n}"}
    requests.send(product, "link", "O link baixa um vírus no computador.", **(data | over))


# --- Queue limit ----------------------------------------------------------------------------------


def test_above_the_limit_new_creations_wait_in_order(
    ana: User, moderator: User, monkeypatch: pytest.MonkeyPatch, django_capture_on_commit_callbacks: Capture
) -> None:
    monkeypatch.setattr(moderation, "QUEUE_CAP", 1)
    first = services.submit(ready(ana, "https://um.example/"), actor=ana)
    second = services.submit(ready(ana, "https://dois.example/", name="Dois"), actor=ana)
    third = services.submit(ready(ana, "https://tres.example/", name="Tres"), actor=ana)
    assert (first.status, second.status, third.status) == ("in_review", "queued", "queued")
    assert second.review_case_id is None
    assert "as soon as there is room" in html_of(client_for(ana).get(url("catalog:detail", second.pk)))
    with django_capture_on_commit_callbacks(execute=True):
        decide(first, moderator)
    assert (status(second), status(third)) == ("in_review", "queued")  # oldest first
    assert services.withdraw(third, actor=ana).status == "draft"  # never entered: nothing to close
    with django_capture_on_commit_callbacks(execute=True):
        decide(second, moderator)
    assert status(third) == "draft"


def test_the_limit_can_be_switched_off(ana: User, monkeypatch: pytest.MonkeyPatch) -> None:
    from apps.core.models import FeatureFlag

    monkeypatch.setattr(moderation, "QUEUE_CAP", 0)
    assert services.submit(ready(ana), actor=ana).status == "queued"
    FeatureFlag.objects.create(key=moderation.QUEUE_LIMIT.key, enabled=False)
    cache.clear()
    assert (
        services.submit(ready(ana, "https://outro.example/", name="Outro"), actor=ana).status == "in_review"
    )
    assert Product.objects.filter(status="queued").count() == 0  # the one waiting went in first


# --- Automatic quarantine -------------------------------------------------------------------------


def test_three_people_warning_of_a_dangerous_link_take_the_page_offline(ana: User, moderator: User) -> None:
    product = live(ana, moderator)
    warn(product, 1)
    warn(product, 2)
    requests.send(product, "wrong", "O preço mudou, agora é gratuito.", email="p9@example.test", ip="1.1.1.1")
    assert status(product) == "published"  # other topics don't count
    warn(product, 3)
    assert status(product) == "hidden"
    response = Client().get(url("catalog:product", product.slug))
    assert response.status_code == 404
    assert "offline for now" in html_of(response)
    assert EmailOutbox.objects.filter(template="catalog/quarantined", to_address=ana.email).exists()
    assert "offline while our team checks" in html_of(client_for(ana).get(url("catalog:detail", product.pk)))


def test_a_trusted_account_is_enough_and_the_team_decides(ana: User, moderator: User) -> None:
    product = live(ana, moderator)
    trusted = account("bia@example.test")
    trusted.level = Level.TRUSTED
    trusted.save()
    warn(product, 1, user=trusted, email="")
    assert status(product) == "hidden"
    case = moderation.queue().get(target_id=product.pk)
    about = moderation.present(case)
    assert about.confirm
    assert about.approve_reason == "scam"
    moderation.decide(case, "reject", "meets_rules", actor_id=moderator.pk, note="O link está ok.")
    assert status(product) == "published"
    assert EmailOutbox.objects.filter(template="catalog/back_online").exists()


def test_a_dangerous_link_confirmed_by_the_team_leaves(ana: User, moderator: User) -> None:
    product = live(ana, moderator)
    for n in (1, 2, 3):
        warn(product, n)
    case = moderation.queue().get(target_id=product.pk)
    moderation.decide(case, "approve", "scam", actor_id=moderator.pk)
    assert status(product) == "removed"


def test_a_new_account_alone_does_not_hide_anything(ana: User, moderator: User) -> None:
    product = live(ana, moderator)
    warn(product, 1, user=account("rui@example.test"), email="")
    assert status(product) == "published"


# --- Blocked words and sites ----------------------------------------------------------------------


def test_listed_words_and_sites_warn_the_reviewer(ana: User, moderator: User) -> None:
    moderation.add_blocked("term", "Crédito Fácil", actor_id=moderator.pk)
    moderation.add_blocked("site", "https://www.golpe.example/x", actor_id=moderator.pk)
    assert sorted(BlockedEntry.objects.values_list("value", flat=True)) == ["credito facil", "golpe.example"]
    with pytest.raises(moderation.ModerationRefused):
        moderation.add_blocked("site", "golpe.example", actor_id=moderator.pk)
    assert moderation.screen(["Ganhe CRÉDITO facil já"], ["app.golpe.example"]) == [
        "credito facil",
        "golpe.example",
    ]
    assert moderation.screen(["creditofacil"], ["golpe.example.org"]) == []
    clean = services.submit(ready(ana), actor=ana)
    flagged = services.submit(ready(ana, "https://app.golpe.example/", name="Outro"), actor=ana)
    checks = {c.label: c.ok for c in moderation.present(moderation.queue().get(target_id=flagged.pk)).checks}
    assert checks["No blocked words or sites"] is False
    checks = {c.label: c.ok for c in moderation.present(moderation.queue().get(target_id=clean.pk)).checks}
    assert checks["No blocked words or sites"] is True


def test_the_team_edits_the_list(moderator: User, ana: User) -> None:
    team = client_for(moderator)
    page = url("moderation:blocklist")
    assert team.post(page, {"kind": "site", "value": "não é site"}).status_code == 422
    team.post(page, {"kind": "term", "value": "pirata", "note": "Pirataria"})
    entry = BlockedEntry.objects.get()
    assert "Pirataria" in html_of(team.get(page))
    team.post(url("moderation:unblock", entry.pk))
    assert not BlockedEntry.objects.exists()
    assert client_for(ana).get(page).status_code == 403


# --- Numbers ---------------------------------------------------------------------------------------


def test_the_overview_shows_the_queue(ana: User, moderator: User) -> None:
    services.submit(ready(ana), actor=ana)
    html = html_of(client_for(moderator).get(url("backoffice:overview")))
    assert "Waiting in the queue" in html
    assert "Time to decide (median, 30 days)" in html
    found = moderation.numbers()
    assert (found.waiting, found.oldest_days) == (1, 0)
