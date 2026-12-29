"""Public API of the `discovery` app.

Other apps must call only functions defined here (docs/04a-esquema-logico.md §1).

Showcases of Explore in the beta (D-036, D-088; docs/03-descoberta.md §0.2), simple rules:
- Discoveries of the week: chosen by the team, each choice for 7 days; at least 4.
- Launches: by date of approval in the last 14 days, at least 4; otherwise "Recently arrived"
  (30 days), at least 4; otherwise nothing.
Diversity (at most 2 per creator, independents first) comes from `catalog.services.arrange`.
The list of the day is kept with the rule version; it is recomputed every few minutes, so a
creation approved now appears the same day.
"""

from __future__ import annotations

from datetime import timedelta

from django.apps import apps as django_apps
from django.core.cache import cache
from django.db.models.signals import post_save
from django.utils import timezone
from django.utils.translation import gettext as _

from apps.catalog import services as catalog
from apps.collections import services as collections
from apps.discovery.models import ShelfResult
from apps.engagement import services as engagement
from apps.events import services as events

RULE = "beta.1"
SIZE = 8
MINIMUM = 4
LAUNCH_DAYS = 14
ARRIVED_DAYS = 30
CACHE_SECONDS = 300
_CACHE_KEY = "vg:discovery:lists"


def _launches() -> tuple[str, list[int]]:
    now = timezone.now()
    for key, days in (("launches", LAUNCH_DAYS), ("arrived", ARRIVED_DAYS)):
        recent = catalog.public().filter(published_at__gte=now - timedelta(days=days))
        chosen = catalog.arrange(catalog.for_cards(recent.order_by("-published_at", "-pk"))[: SIZE * 6], SIZE)
        if len(chosen) >= MINIMUM:
            return key, [p.pk for p in chosen]
    return "launches", []


def _week() -> list[int]:
    chosen = catalog.arrange(catalog.for_cards(catalog.picked())[: SIZE * 6], SIZE)
    return [p.pk for p in chosen] if len(chosen) >= MINIMUM else []


def _keep(shelf: str, ids: list[int]) -> None:
    """The list of the day, as last shown (only written when it changes)."""
    day = timezone.localdate()
    stored = (
        ShelfResult.objects.filter(shelf=shelf, scope="all", day=day).values_list("ids", flat=True).first()
    )
    if stored != ids:
        ShelfResult.objects.update_or_create(
            shelf=shelf, scope="all", day=day, defaults={"ids": ids, "rule_version": RULE}
        )


def lists() -> dict[str, list[int]]:
    """Ids of each showcase now (cached for a few minutes, same for everyone)."""
    found = cache.get(_CACHE_KEY)
    if found is None:
        launch_key, launch_ids = _launches()
        found = {"week": _week(), launch_key: launch_ids}
        for shelf, ids in found.items():
            if ids:
                _keep(shelf, ids)
        cache.set(_CACHE_KEY, found, CACHE_SECONDS)
    return dict(found)


def forget() -> None:
    """After the team changes a choice, show it without waiting."""
    cache.delete(_CACHE_KEY)


def explore_shelves() -> list[catalog.Shelf]:
    texts = {
        "week": (_("Discoveries of the week"), _("Chosen by the VibeGalaxy team this week.")),
        "launches": (_("Launches"), _("Approved in the last 14 days, newest first.")),
        "arrived": (_("Recently arrived"), _("Approved in the last 30 days, newest first.")),
    }
    shelves = []
    for key, ids in lists().items():
        products = catalog.shelf_products(ids)
        if len(products) >= MINIMUM:  # something may have left the site since
            title, why = texts[key]
            shelves.append(catalog.Shelf(key, title, why, [catalog.card(p) for p in products]))
    return shelves


def _changed(**_kwargs: object) -> None:
    forget()


def install() -> None:
    catalog.register_shelves(explore_shelves)
    collections.register_trending(engagement.trending)  # D-060: recommendations in the Collections tab
    catalog.register_recommendations(
        engagement.recommended_products, engagement.most_recommended, engagement.recommendation_count
    )  # D-090, D-095
    catalog.register_numbers(events.totals)  # the creator's numbers in Your creations
    # Approvals, removals and the team's choices show without waiting for the cache.
    post_save.connect(
        _changed, sender=django_apps.get_model("catalog", "Product"), weak=False, dispatch_uid="discovery"
    )
