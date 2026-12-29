"""Editing the top of Explore (D-095). Opened by the pencil that only curators and administrators see."""

from __future__ import annotations

from datetime import date
from typing import Any

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.http import HttpRequest, HttpResponse, HttpResponseBase
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST

from apps.catalog import services, spots
from apps.catalog.models import (
    HOUSES,
    SLIDES_MAX,
    SPOT_LABEL_MAX,
    SPOT_TEXT_MAX,
    SPOT_TITLE_MAX,
    Product,
    Spot,
)
from apps.catalog.needs import LANGUAGES
from apps.catalog.views import ERRORS
from apps.core import backoffice as registry

CAPABILITY = "curate"
SPOT_ERRORS = {
    "no_title": gettext_lazy("Write a title in at least one language."),
    "no_url": gettext_lazy("Paste where the card leads: a page of the site or an https:// address."),
    "bad_url": gettext_lazy("Use a page of the site (starting with /) or an address starting with https://."),
    "bad_dates": gettext_lazy("The end date comes before the start date."),
    "too_many": gettext_lazy("The highlight already has 5 slides. Remove one first."),
    "no_version": gettext_lazy("There is nothing to undo."),
    "image_too_big": ERRORS["image_too_big"],
    "image_invalid": ERRORS["image_invalid"],
}


def _check(request: HttpRequest) -> int:
    if not registry.can(request.user, CAPABILITY):
        raise PermissionDenied
    return int(request.user.pk or 0)


def _search(words: str) -> list[Product]:
    words = " ".join(words.split())[:80]
    if not words:
        return []
    found = services.public().filter(Q(name__unaccent__icontains=words) | Q(slug__icontains=words))
    return list(found.select_related("creator").order_by("name")[:10])


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def board(request: HttpRequest) -> HttpResponseBase:
    """All slides and both house spaces, in order."""
    actor_id = _check(request)
    if request.method == "POST":
        spot = get_object_or_404(Spot, pk=int(request.POST.get("id", "0") or 0), place=Spot.Place.SLIDE)
        spots.move(spot, up=request.POST.get("to") == "up", actor_id=actor_id)
        return redirect(reverse("catalog:spots") + "#slides")
    words = request.GET.get("q", "")
    today = spots.today()
    rows = []
    for spot in spots.slides():
        on_air = spot.is_active and (spot.starts_on is None or spot.starts_on <= today)
        on_air = on_air and (spot.ends_on is None or spot.ends_on >= today)
        rows.append(
            {
                "spot": spot,
                "title": spots.pick(spot.titles) or (spot.product.name if spot.product else ""),
                "kind": _("Creation") if spot.product_id else _("Own message"),
                "on_air": on_air,
                "lost": spot.product_id is None and not spot.url,
            }
        )
    houses = []
    for position in range(1, HOUSES + 1):
        saved = spots.house(position)
        title = spots.pick(saved.titles) if saved else ""
        houses.append({"position": position, "spot": saved, "title": title})
    return render(
        request,
        "catalog/spots.html",
        {
            "rows": rows,
            "houses": houses,
            "full": len(rows) >= SLIDES_MAX,
            "slides_max": SLIDES_MAX,
            "words": words,
            "found": _search(words),
        },
    )


def _texts(source: Any, prefix: str) -> dict[str, str]:
    return {code: source.get(f"{prefix}_{code}", "") for code, _name in LANGUAGES}


def _date(value: str) -> date | None:
    try:
        return date.fromisoformat(value) if value else None
    except ValueError:
        return None


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def edit(request: HttpRequest, pk: int | None = None, house: int | None = None) -> HttpResponseBase:
    actor_id = _check(request)
    spot: Spot | None = get_object_or_404(Spot, pk=pk) if pk else None
    if house is not None:
        if not 1 <= house <= HOUSES:
            raise PermissionDenied
        spot = spots.house(house)
    place = spot.place if spot else (Spot.Place.HOUSE if house else Spot.Place.SLIDE)
    product = spot.product if spot else None
    wanted = request.GET.get("product", "") or request.POST.get("product", "")
    if spot is None and place == Spot.Place.SLIDE and wanted.isdecimal():
        product = get_object_or_404(services.public(), pk=int(wanted))
    errors: dict[str, str] = {}
    data: dict[str, Any] = {
        "labels": dict(spot.labels) if spot else {},
        "titles": dict(spot.titles) if spot else {},
        "texts": dict(spot.texts) if spot else {},
        "url": spot.url if spot else "",
        "starts_on": spot.starts_on.isoformat() if spot and spot.starts_on else "",
        "ends_on": spot.ends_on.isoformat() if spot and spot.ends_on else "",
        "is_active": spot.is_active if spot else True,
    }
    if request.method == "POST":
        data = {
            "labels": _texts(request.POST, "label"),
            "titles": _texts(request.POST, "title"),
            "texts": _texts(request.POST, "text"),
            "url": request.POST.get("url", ""),
            "starts_on": request.POST.get("starts_on", ""),
            "ends_on": request.POST.get("ends_on", ""),
            "is_active": request.POST.get("active") == "yes",
        }
        try:
            upload = request.FILES.get("image")
            image = spots.clean_image(upload, place) if upload else None
            saved = spots.save(
                spot,
                place=place,
                position=house or 0,
                product=product,
                labels=data["labels"],
                titles=data["titles"],
                texts=data["texts"],
                url=str(data["url"]),
                starts_on=_date(str(data["starts_on"])),
                ends_on=_date(str(data["ends_on"])),
                is_active=bool(data["is_active"]),
                image=image,
                remove_image=request.POST.get("remove_image") == "yes",
                actor_id=actor_id,
            )
        except spots.SpotRefused as error:
            errors[error.field or "form"] = str(SPOT_ERRORS[error.code])
        else:
            messages.success(request, _("Saved. It is already on Explore."))
            return redirect(f"{reverse('catalog:spot', args=[saved.pk])}")
    fields = [
        {
            "code": code,
            "language": language,
            "label": data["labels"].get(code, ""),
            "title": data["titles"].get(code, ""),
            "text": data["texts"].get(code, ""),
        }
        for code, language in LANGUAGES
    ]
    current = (request.LANGUAGE_CODE or "en").lower()
    fields.sort(key=lambda f: f["code"] != current)
    response: HttpResponse = render(
        request,
        "catalog/spot_edit.html",
        {
            "spot": spot,
            "place": place,
            "house": house or (spot.position if spot and place == Spot.Place.HOUSE else None),
            "product": services.card(product) if product else None,
            "product_id": product.pk if product else "",
            "fields": fields,
            "data": data,
            "errors": errors,
            "can_undo": bool(spot and spot.versions.exists()),
            "label_max": SPOT_LABEL_MAX,
            "title_max": SPOT_TITLE_MAX,
            "text_max": SPOT_TEXT_MAX,
            "image_size": "1280 x 720" if place == Spot.Place.SLIDE else "480 x 300",
        },
        status=422 if errors else 200,
    )
    return response


@never_cache
@login_required
@require_POST
def undo(request: HttpRequest, pk: int) -> HttpResponseBase:
    actor_id = _check(request)
    spot = get_object_or_404(Spot, pk=pk)
    try:
        spots.undo(spot, actor_id=actor_id)
    except spots.SpotRefused as error:
        messages.error(request, str(SPOT_ERRORS[error.code]))
    else:
        messages.success(request, _("Undone. It is back to how it was."))
    return redirect("catalog:spot", pk=pk)


@never_cache
@login_required
@require_POST
def delete(request: HttpRequest, pk: int) -> HttpResponseBase:
    actor_id = _check(request)
    spots.delete(get_object_or_404(Spot, pk=pk, place=Spot.Place.SLIDE), actor_id=actor_id)
    messages.success(request, _("Removed from the highlight."))
    return redirect("catalog:spots")
