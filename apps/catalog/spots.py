"""Top of Explore (D-095): the rotating highlight and the two house spaces, edited on the page itself.

The team (curators and administrators) changes them with the pencil that only they see. Every change
keeps the previous state, so "Undo" can put it back. Without anything set, the highlight shows the
automatic highlight of D-088 and the house spaces show fixed messages; the top is never empty.
"""

from __future__ import annotations

import uuid
from datetime import date
from functools import partial
from typing import IO, Any

from django.core.files.base import ContentFile, File
from django.db import transaction
from django.db.models import Q, QuerySet
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import get_language
from django.utils.translation import gettext as _

from apps.audit import services as audit
from apps.catalog import explore, services
from apps.catalog.models import (
    HOUSES,
    SLIDES_MAX,
    SPOT_LABEL_MAX,
    SPOT_TEXT_MAX,
    SPOT_TITLE_MAX,
    Product,
    Spot,
    SpotVersion,
)
from apps.catalog.needs import LANGUAGES
from apps.core import images

TARGET = "spot"
SLIDE_SIZE = (1280, 720)
HOUSE_SIZE = (480, 300)
IMAGE_MAX_BYTES = 8 * 1024 * 1024
IMAGE_MAX_PIXELS = 64_000_000
VERSIONS_KEPT = 10
FIELDS = ("labels", "titles", "texts")
LIMITS = {"labels": SPOT_LABEL_MAX, "titles": SPOT_TITLE_MAX, "texts": SPOT_TEXT_MAX}


class SpotRefused(Exception):
    """Codes: no_title, bad_url, bad_dates, too_many, image_too_big, image_invalid, no_version."""

    def __init__(self, code: str, field: str = "") -> None:
        super().__init__(code)
        self.code = code
        self.field = field


def today() -> date:
    return timezone.localdate()


def _on_air(found: QuerySet[Spot], today: date) -> QuerySet[Spot]:
    return found.filter(is_active=True).filter(
        Q(starts_on__isnull=True) | Q(starts_on__lte=today), Q(ends_on__isnull=True) | Q(ends_on__gte=today)
    )


def pick(values: dict[str, str], language: str | None = None) -> str:
    """The text in this language; otherwise the first one filled."""
    language = (language or get_language() or "en").lower()
    if values.get(language):
        return values[language]
    return next((values[code] for code, _name in LANGUAGES if values.get(code)), "")


def slides() -> list[Spot]:
    return list(Spot.objects.filter(place=Spot.Place.SLIDE).select_related("product"))


def house(position: int) -> Spot | None:
    return Spot.objects.filter(place=Spot.Place.HOUSE, position=position).first()


def _house_default(position: int) -> dict[str, Any]:
    if position == 1:
        return {
            "label": _("From the team"),
            "title": _("Collections"),
            "text": _("Lists put together by the team and the community."),
            "url": reverse("collections:index"),
            "link": _("See collections"),
        }
    return {
        "label": _("New here?"),
        "title": _("Show your creation"),
        "text": _("A free page that leads to wherever you sell it."),
        "url": reverse("catalog:start"),
        "link": _("Publish your creation"),
    }


def _product_slide(product: Product, spot: Spot | None) -> dict[str, Any]:
    card = services.card(product)
    label = pick(spot.labels) if spot else ""
    title = pick(spot.titles) if spot else ""
    text = pick(spot.texts) if spot else ""
    image = spot.image.url if spot and spot.image else ""
    return {
        "id": spot.pk if spot else None,
        "label": label or (_("Team pick") if spot else _("Highlight")),
        "title": title or card["name"],
        "text": text or card["tagline"],
        "url": card["url"],
        "image_url": image,
        "card": card,
        "external": False,
    }


def _own_slide(spot: Spot) -> dict[str, Any]:
    return {
        "id": spot.pk,
        "label": pick(spot.labels) or _("From the team"),
        "title": pick(spot.titles),
        "text": pick(spot.texts),
        "url": spot.url,
        "image_url": spot.image.url if spot.image else "",
        "card": None,
        "external": spot.url.startswith("http"),
    }


def top() -> dict[str, Any]:
    """What the top of Explore shows today."""
    now = today()
    live = set(services.public().values_list("pk", flat=True))
    shown: list[dict[str, Any]] = []
    on_air = _on_air(Spot.objects.filter(place=Spot.Place.SLIDE), now).select_related("product")
    for spot in on_air.prefetch_related("product__translations", "product__media", "product__creator"):
        if spot.product_id is not None:
            if spot.product is not None and spot.product_id in live:
                shown.append(_product_slide(spot.product, spot))
        elif pick(spot.titles):
            shown.append(_own_slide(spot))
        if len(shown) == SLIDES_MAX:
            break
    automatic = None
    if not shown:
        automatic = explore.featured()
        if automatic is not None:
            shown.append(_product_slide(automatic, None))
    houses = []
    for position in range(1, HOUSES + 1):
        found = _on_air(Spot.objects.filter(place=Spot.Place.HOUSE, position=position), now).first()
        if found is not None and pick(found.titles):
            houses.append(
                {
                    "position": position,
                    "id": found.pk,
                    "label": pick(found.labels),
                    "title": pick(found.titles),
                    "text": pick(found.texts),
                    "url": found.url,
                    "link": _("See more"),
                    "image_url": found.image.url if found.image else "",
                    "external": found.url.startswith("http"),
                }
            )
        else:
            houses.append({"position": position, "id": None, "image_url": "", **_house_default(position)})
    return {"slides": shown, "houses": houses, "automatic_id": automatic.pk if automatic else None}


def clean_image(upload: File[Any] | IO[bytes], place: str) -> bytes:
    try:
        return images.to_webp(
            upload,
            SLIDE_SIZE if place == Spot.Place.SLIDE else HOUSE_SIZE,
            crop=True,
            max_bytes=IMAGE_MAX_BYTES,
            max_pixels=IMAGE_MAX_PIXELS,
        )
    except images.ImageRefused as error:
        raise SpotRefused(f"image_{error.code}", "image") from error


def _snapshot(spot: Spot) -> dict[str, Any]:
    return {
        "product": spot.product_id,
        "labels": spot.labels,
        "titles": spot.titles,
        "texts": spot.texts,
        "url": spot.url,
        "starts_on": spot.starts_on.isoformat() if spot.starts_on else None,
        "ends_on": spot.ends_on.isoformat() if spot.ends_on else None,
        "is_active": spot.is_active,
    }


def _clean_texts(values: dict[str, str], field: str) -> dict[str, str]:
    limit = LIMITS[field]
    return {code: " ".join(values.get(code, "").split())[:limit] for code, _name in LANGUAGES}


def _check_url(url: str) -> str:
    url = url.strip()
    if url and not (url.startswith("https://") or (url.startswith("/") and not url.startswith("//"))):
        raise SpotRefused("bad_url", "url")
    return url


def _delete_file_later(name: str) -> None:
    if (
        not name
        or Spot.objects.filter(image=name).exists()
        or SpotVersion.objects.filter(image=name).exists()
    ):
        return
    storage = Spot._meta.get_field("image").storage
    transaction.on_commit(partial(storage.delete, name))


def _keep_version(spot: Spot, actor_id: int | None) -> None:
    SpotVersion.objects.create(
        spot=spot, data=_snapshot(spot), image=str(spot.image.name or ""), actor_id=actor_id
    )
    for old in spot.versions.all()[VERSIONS_KEPT:]:
        name = old.image
        old.delete()
        _delete_file_later(name)


@transaction.atomic
def save(
    spot: Spot | None,
    *,
    place: str,
    position: int,
    product: Product | None,
    labels: dict[str, str],
    titles: dict[str, str],
    texts: dict[str, str],
    url: str,
    starts_on: date | None,
    ends_on: date | None,
    is_active: bool,
    image: bytes | None,
    remove_image: bool,
    actor_id: int,
) -> Spot:
    """Creates or changes a spot. `image` comes from `clean_image`; None keeps the current one."""
    cleaned = {
        field: _clean_texts(value, field)
        for field, value in zip(FIELDS, (labels, titles, texts), strict=True)
    }
    url = _check_url(url)
    if product is None and not any(cleaned["titles"].values()):
        raise SpotRefused("no_title", "title")
    if product is None and not url:
        raise SpotRefused("no_url", "url")
    if starts_on and ends_on and ends_on < starts_on:
        raise SpotRefused("bad_dates", "ends_on")
    if spot is None:
        if place == Spot.Place.SLIDE and Spot.objects.filter(place=place).count() >= SLIDES_MAX:
            raise SpotRefused("too_many")
        if place == Spot.Place.SLIDE:
            last = Spot.objects.filter(place=place).order_by("-position").first()
            position = (last.position + 1) if last else 1
        spot = Spot(place=place, position=position)
        created = True
    else:
        spot = Spot.objects.select_for_update().get(pk=spot.pk)
        _keep_version(spot, actor_id)
        created = False
    old_image = str(spot.image.name or "")
    spot.product = product
    spot.labels, spot.titles, spot.texts = cleaned["labels"], cleaned["titles"], cleaned["texts"]
    spot.url = "" if product is not None else url
    spot.starts_on, spot.ends_on, spot.is_active = starts_on, ends_on, is_active
    spot.updated_by_id = actor_id
    if image is not None:
        spot.image.save(f"{uuid.uuid4().hex}.webp", ContentFile(image), save=False)
    elif remove_image:
        spot.image = ""
    spot.save()
    if old_image and old_image != str(spot.image.name or ""):
        _delete_file_later(old_image)
    audit.record(
        "spot.created" if created else "spot.changed",
        target_type=TARGET,
        target_id=spot.pk,
        actor_id=actor_id,
        data={"place": spot.place, "position": spot.position},
    )
    return spot


@transaction.atomic
def undo(spot: Spot, *, actor_id: int) -> Spot:
    """Back to how it was before the last change."""
    spot = Spot.objects.select_for_update().get(pk=spot.pk)
    version = spot.versions.first()
    if version is None:
        raise SpotRefused("no_version")
    current_image = str(spot.image.name or "")
    data = version.data
    product = services.public().filter(pk=data.get("product")).first() if data.get("product") else None
    spot.product = product
    spot.labels, spot.titles, spot.texts = data["labels"], data["titles"], data["texts"]
    spot.url = data["url"]
    spot.starts_on = date.fromisoformat(data["starts_on"]) if data["starts_on"] else None
    spot.ends_on = date.fromisoformat(data["ends_on"]) if data["ends_on"] else None
    spot.is_active = data["is_active"]
    spot.image = version.image
    spot.updated_by_id = actor_id
    spot.save()
    version.delete()
    if current_image != version.image:
        _delete_file_later(current_image)
    audit.record("spot.undone", target_type=TARGET, target_id=spot.pk, actor_id=actor_id)
    return spot


@transaction.atomic
def delete(spot: Spot, *, actor_id: int) -> None:
    names = [str(spot.image.name or ""), *spot.versions.values_list("image", flat=True)]
    pk = spot.pk
    spot.delete()
    for name in set(names):
        _delete_file_later(name)
    audit.record("spot.deleted", target_type=TARGET, target_id=pk, actor_id=actor_id)


@transaction.atomic
def move(spot: Spot, *, up: bool, actor_id: int) -> None:
    ordered = list(Spot.objects.select_for_update().filter(place=Spot.Place.SLIDE).order_by("position", "pk"))
    index = next(i for i, s in enumerate(ordered) if s.pk == spot.pk)
    other = index - 1 if up else index + 1
    if 0 <= other < len(ordered):
        ordered[index], ordered[other] = ordered[other], ordered[index]
    for position, item in enumerate(ordered, start=1):
        if item.position != position:
            item.position = position
            item.save(update_fields=["position", "updated_at"])
    audit.record("spot.moved", target_type=TARGET, target_id=spot.pk, actor_id=actor_id, data={"up": up})
