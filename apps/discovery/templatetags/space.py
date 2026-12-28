"""Blocks of the Profile tab (E-F4.8 and the tab adjustment of D-090, "Panel" layout of D-047).

`identity` does not import the apps that hold these lists; its template loads this library.
"""

from __future__ import annotations

from typing import Any

from django import template
from django.urls import reverse
from django.utils.translation import gettext as _

from apps.catalog import services as catalog
from apps.catalog.models import Product
from apps.collections import services as collections
from apps.creators import services as creators
from apps.engagement import services as engagement
from apps.messaging import services as messaging

register = template.Library()
SHOWN = 8
WORKS_SHOWN = 3  # the fourth place is "+ Publish"
LIVE = {Product.Status.PUBLISHED}
WAITING = {Product.Status.QUEUED, Product.Status.IN_REVIEW}


def _works(user: Any) -> tuple[list[dict[str, Any]], int]:
    found = catalog.managed(user).exclude(status=Product.Status.REMOVED)
    total = found.count()
    works = []
    for product in catalog.for_cards(found)[:WORKS_SHOWN]:
        card = catalog.card(product)
        tone = "success" if product.status in LIVE else "warning" if product.status in WAITING else ""
        card |= {
            "url": reverse("catalog:detail", args=[product.pk]),
            "slug": "",  # no heart on your own work
            "status": product.get_status_display(),
            "tone": tone,
        }
        works.append(card)
    return works, total


def _tasks(user: Any, saved_total: int, works_total: int) -> list[dict[str, Any]]:
    """Up to three next steps; shown until all are done."""
    profile = creators.personal_profile(user)
    named = bool(profile and profile.handle and profile.display_name)
    steps = [named, bool(profile and profile.avatar), bool(profile and profile.bio)]
    tasks = [
        {
            "title": _("Complete your profile"),
            "text": _("A photo and a sentence about you. %(done)s of 3 done.") % {"done": sum(steps)},
            "url": reverse("creators:edit") if named else reverse("creators:welcome"),
            "steps": steps,
            "done": all(steps),
        },
        {
            "title": _("Publish your first creation"),
            "text": _("Paste the link; the draft fills itself in."),
            "url": reverse("catalog:start"),
            "done": works_total > 0,
        },
        {
            "title": _("Save a creation"),
            "text": _("Tap the heart on a creation to keep it on this page."),
            "url": reverse("catalog:explore"),
            "done": saved_total > 0,
        },
    ]
    return tasks if not all(t["done"] for t in tasks) else []


@register.simple_tag
def my_space(user: Any) -> dict[str, Any]:
    saved = engagement.saved_cards(user)
    works, works_total = _works(user)
    return {
        "saved": saved[:SHOWN],
        "saved_total": len(saved),
        "works": works,
        "works_total": works_total,
        "following": collections.followed(user),
        "recommendations": engagement.own(user),
        "tasks": _tasks(user, len(saved), works_total),
        "unread_talks": messaging.unread_count(user),
    }
