"""Public API of the `collections` app.

Other apps must call only functions defined here (docs/04a-esquema-logico.md §1).

Collections of the beta (D-048, D-052, D-059): made by the team (capability `curate`), followed
by anyone signed in. Each item has a "why it is here" note; up to 4 items make the cover (the
first 4 when none is marked). Only live creations show: an item whose page leaves the site
disappears from the collection at once.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from django.db import transaction
from django.db.models import Count, Max, Q, QuerySet
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

from apps.audit import services as audit
from apps.catalog import services as catalog
from apps.catalog.models import Product
from apps.collections.models import (
    COVERS,
    DESCRIPTION_MAX,
    NOTE_MAX,
    TITLE_MAX,
    Collection,
    CollectionFollow,
    CollectionItem,
    CollectionTranslation,
)
from apps.core import backoffice
from apps.identity.models import User

Status = Collection.Status
TARGET = "collection"
CAPABILITY = "curate"
MODES_FROM = 8  # with fewer collections the view selector stays hidden (E-F4.8 sketch)
MODES = ("gallery", "list", "feed", "compact")
ITEMS_MAX = 100


class CollectionRefused(Exception):
    def __init__(self, code: str, field: str = "") -> None:
        super().__init__(code)
        self.code = code
        self.field = field


def can_edit(user: Any) -> bool:
    return backoffice.can(user, CAPABILITY)


def public() -> QuerySet[Collection]:
    return Collection.objects.filter(status=Status.PUBLISHED)


def text(collection: Collection) -> CollectionTranslation:
    found = next((t for t in collection.translations.all() if t.is_original), None)
    return found or CollectionTranslation(collection=collection, language="en", title=collection.slug)


def _live_items(collection: Collection) -> QuerySet[CollectionItem]:
    return collection.items.filter(product__in=catalog.public())


def items(collection: Collection) -> list[tuple[CollectionItem, dict[str, Any]]]:
    rows = list(_live_items(collection).order_by("position", "pk"))
    products = catalog.for_cards(catalog.public().filter(pk__in=[r.product_id for r in rows]))
    cards = {p.pk: catalog.card(p) for p in products}
    return [(row, cards[row.product_id]) for row in rows if row.product_id in cards]


def _cover_cards(collection: Collection, found: list[tuple[CollectionItem, dict[str, Any]]]) -> list[Any]:
    marked = [card for row, card in found if row.is_cover]
    return (marked or [card for _row, card in found])[:COVERS]


@dataclass(frozen=True)
class Card:
    """Data for the collection card (COMP-24)."""

    url: str
    name: str
    description: str
    team: bool
    by: str
    count: int
    followers: int
    items: list[dict[str, Any]]
    slug: str
    first: list[dict[str, Any]]  # first items, for the "feed" view


def cards(collections: list[Collection]) -> list[Card]:
    found = []
    follows = dict(
        CollectionFollow.objects.filter(collection__in=collections)
        .values("collection_id")
        .annotate(n=Count("pk"))
        .values_list("collection_id", "n")
    )
    for collection in collections:
        rows = items(collection)
        t = text(collection)
        found.append(
            Card(
                url=reverse("collections:page", args=[collection.slug]),
                name=t.title,
                description=t.description,
                team=collection.owner_kind == Collection.Owner.TEAM,
                by="",
                count=len(rows),
                followers=follows.get(collection.pk, 0),
                items=_cover_cards(collection, rows),
                slug=collection.slug,
                first=[card for _row, card in rows[:4]],
            )
        )
    return found


def listed() -> list[Collection]:
    """Published collections with at least one live item, newest first."""
    found = public().prefetch_related("translations").order_by("-published_at", "-pk")
    return [c for c in found if _live_items(c).exists()]


def featured(collections: list[Collection]) -> Collection | None:
    """The one the team marked; otherwise the newest."""
    return next((c for c in collections if c.is_featured), collections[0] if collections else None)


def followers(collection: Collection) -> int:
    return CollectionFollow.objects.filter(collection=collection).count()


def containing(product: Product) -> list[Card]:
    """Collections this creation is in (shown on its page)."""
    found = public().filter(items__product=product).prefetch_related("translations").distinct()
    return cards(list(found[:6]))


# --- Following -------------------------------------------------------------------------------------


def toggle_follow(user: User, collection: Collection) -> bool:
    deleted, _rows = CollectionFollow.objects.filter(user=user, collection=collection).delete()
    if deleted:
        return False
    if collection.status != Status.PUBLISHED:
        raise CollectionRefused("not_found")
    CollectionFollow.objects.get_or_create(user=user, collection=collection)
    return True


def followed_slugs(user: User, slugs: list[str]) -> list[str]:
    found = CollectionFollow.objects.filter(user=user, collection__slug__in=slugs[:60])
    return list(found.values_list("collection__slug", flat=True))


def followed(user: User) -> list[Card]:
    ids = (
        CollectionFollow.objects.filter(user=user)
        .order_by("-created_at")
        .values_list("collection_id", flat=True)
    )
    found = {c.pk: c for c in public().filter(pk__in=list(ids)).prefetch_related("translations")}
    return cards([found[pk] for pk in ids if pk in found])


# --- The team edits --------------------------------------------------------------------------------


def _check(actor: User) -> None:
    if not can_edit(actor):
        raise CollectionRefused("forbidden")


def _line(value: str, limit: int, name: str, required: bool = True) -> str:
    value = " ".join(value.split())
    if required and not value:
        raise CollectionRefused("required", name)
    if len(value) > limit:
        raise CollectionRefused("too_long", name)
    return value


def _free_slug(title: str) -> str:
    base = slugify(title)[:80] or "collection"
    slug, n = base, 2
    while Collection.objects.filter(slug=slug).exists():
        slug, n = f"{base}-{n}", n + 1
    return slug


@transaction.atomic
def create(actor: User, title: str, description: str = "", language: str = "pt-br") -> Collection:
    _check(actor)
    title = _line(title, TITLE_MAX, "title")
    description = description.strip()
    if len(description) > DESCRIPTION_MAX:
        raise CollectionRefused("too_long", "description")
    collection = Collection.objects.create(slug=_free_slug(title), author=actor)
    CollectionTranslation.objects.create(
        collection=collection, language=language, is_original=True, title=title, description=description
    )
    audit.record("collection.created", target_type=TARGET, target_id=collection.pk, actor_id=actor.pk)
    return collection


@transaction.atomic
def save_text(collection: Collection, actor: User, title: str, description: str) -> None:
    _check(actor)
    t = text(collection)
    t.title = _line(title, TITLE_MAX, "title")
    t.description = description.strip()
    if len(t.description) > DESCRIPTION_MAX:
        raise CollectionRefused("too_long", "description")
    t.collection = collection
    t.save()
    collection.save(update_fields=["updated_at"])


@transaction.atomic
def set_status(collection: Collection, actor: User, status: str) -> None:
    """Publish, take off the site (hidden) or back to draft."""
    _check(actor)
    if status not in (Status.PUBLISHED, Status.HIDDEN, Status.DRAFT):
        raise CollectionRefused("invalid")
    if status == Status.PUBLISHED and not _live_items(collection).exists():
        raise CollectionRefused("empty")
    collection.status = status
    if status == Status.PUBLISHED and collection.published_at is None:
        collection.published_at = timezone.now()
    if status != Status.PUBLISHED:
        collection.is_featured = False
    collection.save()
    audit.record(f"collection.{status}", target_type=TARGET, target_id=collection.pk, actor_id=actor.pk)


@transaction.atomic
def set_featured(collection: Collection, actor: User, on: bool) -> None:
    """Only one collection is the highlight of the Collections tab."""
    _check(actor)
    if on and collection.status != Status.PUBLISHED:
        raise CollectionRefused("not_published")
    Collection.objects.filter(is_featured=True).update(is_featured=False)
    if on:
        Collection.objects.filter(pk=collection.pk).update(is_featured=True)
    audit.record(
        "collection.featured" if on else "collection.unfeatured",
        target_type=TARGET,
        target_id=collection.pk,
        actor_id=actor.pk,
    )


@transaction.atomic
def add(collection: Collection, actor: User, product: Product, note: str = "") -> CollectionItem:
    _check(actor)
    if not catalog.public().filter(pk=product.pk).exists():
        raise CollectionRefused("not_found")
    if collection.items.count() >= ITEMS_MAX:
        raise CollectionRefused("full")
    note = _line(note, NOTE_MAX, "note", required=False)
    last = collection.items.aggregate(m=Max("position"))["m"]
    item, created = CollectionItem.objects.get_or_create(
        collection=collection,
        product=product,
        defaults={"position": 0 if last is None else last + 1, "note": note, "added_by": actor},
    )
    if not created:
        raise CollectionRefused("already")
    collection.save(update_fields=["updated_at"])
    return item


def _item(collection: Collection, item_id: int) -> CollectionItem:
    found = collection.items.filter(pk=item_id).first()
    if found is None:
        raise CollectionRefused("not_found")
    return found


@transaction.atomic
def edit_item(collection: Collection, actor: User, item_id: int, note: str, cover: bool) -> None:
    _check(actor)
    item = _item(collection, item_id)
    item.note = _line(note, NOTE_MAX, "note", required=False)
    if cover and not item.is_cover and collection.items.filter(is_cover=True).count() >= COVERS:
        raise CollectionRefused("covers")
    item.is_cover = cover
    item.save(update_fields=["note", "is_cover"])


@transaction.atomic
def move(collection: Collection, actor: User, item_id: int, step: int) -> None:
    """One place up (-1) or down (+1)."""
    _check(actor)
    rows = list(collection.items.select_for_update().order_by("position", "pk"))
    index = next((i for i, row in enumerate(rows) if row.pk == item_id), None)
    if index is None:
        raise CollectionRefused("not_found")
    other = index + (1 if step > 0 else -1)
    if 0 <= other < len(rows):
        rows[index], rows[other] = rows[other], rows[index]
    for position, row in enumerate(rows):
        if row.position != position:
            CollectionItem.objects.filter(pk=row.pk).update(position=position)


@transaction.atomic
def remove(collection: Collection, actor: User, item_id: int) -> None:
    _check(actor)
    _item(collection, item_id).delete()  # the order of the others stays; gaps are fine


def editable() -> QuerySet[Collection]:
    """What the team sees: every collection that is not removed."""
    return (
        Collection.objects.exclude(status=Status.REMOVED)
        .prefetch_related("translations")
        .order_by("-updated_at")
    )


def search_products(words: str, exclude: list[int]) -> list[Product]:
    words = " ".join(words.split())[:80]
    if not words:
        return []
    found = catalog.public().filter(Q(name__unaccent__icontains=words) | Q(slug__icontains=words))
    return list(catalog.for_cards(found.exclude(pk__in=exclude)).order_by("name")[:10])


# --- Hooks -----------------------------------------------------------------------------------------

TrendingSource = Callable[[], tuple[str, list[Any]]]
_trending: list[TrendingSource] = []


def register_trending(source: TrendingSource) -> None:
    """ "Trending in the community" comes from recommendations (D-060), registered by `discovery`."""
    _trending[:] = [source]


def trending() -> tuple[str, list[Any]]:
    return _trending[0]() if _trending else ("latest", [])


def forget(user_id: int) -> None:
    CollectionFollow.objects.filter(user_id=user_id).delete()


def export(user: User) -> dict[str, Any]:
    return {
        "following": list(
            CollectionFollow.objects.filter(user=user).values_list("collection__slug", flat=True)
        )
    }


def _page(product: Product) -> dict[str, Any]:
    return {"in_collections": containing(product)}


def install() -> None:
    catalog.register_page_extra(_page)
