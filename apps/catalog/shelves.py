"""Showcases of the beta (E-F4.5 part 2; D-036, D-088; docs/03-descoberta.md §0).

Simple rules until there is data for the D-007 formulas. Every showcase:
- shows nothing below its minimum (never filled with items that have no signal);
- keeps at most 2 creations of the same creator;
- gives independent creators at least 2 of every 3 positions when there are enough of them.

The page of a creation shows "Similar" or "More in the category" (computed here, on reading).
Explore shows the showcases other apps register through `services.register_shelves`:
`discovery` records the list of each day with the version of the rule.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Sequence
from typing import Any

from django.db.models import Count, Exists, OuterRef, QuerySet

from apps.catalog import services
from apps.catalog.models import Product, ProductMedia, ProductNeed
from apps.creators import services as creators

PER_CREATOR = 2
SIMILAR_MIN = 3
CATEGORY_MIN = 4
SIZE = 8
LOOK = 60  # candidates read for one showcase


def _independent(product: Product) -> bool:
    return product.creator is not None and product.creator.classification in creators.INDEPENDENT


def arrange(products: Iterable[Product], size: int = SIZE) -> list[Product]:
    """Keep the order given, with the diversity rules of every showcase."""
    seen: Counter[int | None] = Counter()
    allowed = []
    for product in products:
        if seen[product.creator_id] < PER_CREATOR:
            seen[product.creator_id] += 1
            allowed.append(product)
    indie = [p for p in allowed if _independent(p)]
    others = [p for p in allowed if not _independent(p)]
    chosen: list[Product] = []
    while len(chosen) < size and (indie or others):
        wants_indie = len(chosen) % 3 != 2  # positions 1 and 2 of every 3
        source = indie if (indie and wants_indie) or not others else others
        chosen.append(source.pop(0))
    return chosen


def by_ids(ids: Sequence[int]) -> list[Product]:
    """A stored list, in its order; what left the site since then is simply skipped."""
    found = {p.pk: p for p in services.for_cards(services.public().filter(pk__in=ids))}
    return [found[pk] for pk in ids if pk in found]


def cards(products: Iterable[Product]) -> list[dict[str, Any]]:
    return [services.card(p) for p in products]


# --- Page of a creation ----------------------------------------------------------------------------


def _best_first(products: QuerySet[Product]) -> QuerySet[Product]:
    """Better-filled pages first (with an image, more categories), then the newest."""
    cover = ProductMedia.objects.filter(product=OuterRef("pk"), position=0)
    return products.annotate(has_cover=Exists(cover), filled=Count("need_links", distinct=True)).order_by(
        "-has_cover", "-filled", "-published_at", "-pk"
    )


def related(product: Product) -> services.Shelf | None:
    """Similar (same main category and same kind) or, with too few, More in the category."""
    main = ProductNeed.objects.filter(product=product, position=0).select_related("need").first()
    if main is None:
        return None
    others = services.public().exclude(pk=product.pk)
    if product.creator_id is not None:
        others = others.exclude(creator_id=product.creator_id)  # the creator's own are listed apart
    in_category = others.filter(Exists(ProductNeed.objects.filter(product=OuterRef("pk"), need=main.need)))
    similar = arrange(services.for_cards(_best_first(in_category.filter(format=product.format))[:LOOK]))
    if len(similar) >= SIMILAR_MIN:
        return services.Shelf("similar", "", "", cards(similar))
    more = arrange(services.for_cards(_best_first(in_category)[:LOOK]))
    if len(more) >= CATEGORY_MIN:
        return services.Shelf("category", "", "", cards(more))
    return None
