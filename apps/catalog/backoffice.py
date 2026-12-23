"""Administration: categories (D-082). The team changes the list that creations choose from."""

from __future__ import annotations

from typing import Any

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpRequest, HttpResponse, HttpResponseBase
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST

from apps.catalog import explore, needs, services
from apps.catalog.models import NEED_HINT_MAX, NEED_NAME_MAX, Need
from apps.catalog.views import ERRORS
from apps.core import backoffice as registry
from apps.creators import services as creators

CAPABILITY = "curate"
PICKED_MIN = 4  # below it the showcase does not appear (docs/03-descoberta.md §0.2)


def install() -> None:
    registry.register(
        registry.Section("categories", gettext_lazy("Categories"), 37, CAPABILITY, "catalog:categories")
    )
    registry.register(
        registry.Section(
            "featured", gettext_lazy("Highlight and discoveries"), 38, CAPABILITY, "catalog:featured"
        )
    )


def _check(request: HttpRequest) -> int:
    if not registry.can(request.user, CAPABILITY):
        raise PermissionDenied
    return int(request.user.pk or 0)


def _texts(source: Any, prefix: str) -> dict[str, str]:
    return {code: source.get(f"{prefix}_{code}", "") for code, _name in needs.LANGUAGES}


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def categories(request: HttpRequest) -> HttpResponseBase:
    actor_id = _check(request)
    wanted = request.GET.get("id", "")
    selected = get_object_or_404(Need, pk=int(wanted)) if wanted.isdecimal() else None
    kind = selected.kind if selected else request.GET.get("new", "")
    editing = selected is not None or kind in Need.Kind.values
    names = dict(selected.names) if selected else {}
    hints = dict(selected.hints) if selected else {}
    active = selected.is_active if selected else True
    errors: dict[str, str] = {}
    if request.method == "POST" and editing:
        names, hints = _texts(request.POST, "name"), _texts(request.POST, "hint")
        words = _texts(request.POST, "words")
        active = request.POST.get("active") == "yes"
        try:
            saved = needs.save(
                selected,
                names=names,
                hints=hints,
                is_active=active,
                actor_id=actor_id,
                kind=kind,
                synonyms=words,
            )
        except needs.NeedRefused as error:
            errors[error.field] = str(ERRORS[error.code])
        else:
            messages.success(request, _("Saved."))
            return redirect(f"{reverse('catalog:categories')}?id={saved.pk}")
    fields = [
        {
            "code": code,
            "language": language,
            "name": names.get(code, ""),
            "hint": hints.get(code, ""),
            "words": ", ".join(selected.synonyms.get(code, [])) if selected else "",
            "name_error": errors.get(f"name_{code}", ""),
            "hint_error": errors.get(f"hint_{code}", ""),
        }
        for code, language in needs.LANGUAGES
    ]
    context = {
        "active": "categories",
        "groups": [
            {
                "kind": value,
                "label": title,
                "rows": [
                    {"need": need, "label": needs.label(need), "hint": needs.hint(need)}
                    for need in needs.listed(value)
                ],
            }
            for value, title in Need.Kind.choices
        ],
        "others": needs.other_answers(),
        "selected": selected,
        "selected_label": needs.label(selected) if selected else "",
        "editing": editing,
        "is_on": active,
        "fields": fields,
        "name_max": NEED_NAME_MAX,
        "hint_max": NEED_HINT_MAX,
    }
    response: HttpResponse = render(
        request, "catalog/categories.html", context, status=422 if errors else 200
    )
    return response


@never_cache
@login_required
@require_POST
def move(request: HttpRequest, pk: int) -> HttpResponseBase:
    actor_id = _check(request)
    needs.move(get_object_or_404(Need, pk=pk), up=request.POST.get("to") == "up", actor_id=actor_id)
    return redirect("catalog:categories")


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def featured(request: HttpRequest) -> HttpResponseBase:
    actor_id = _check(request)
    if request.method == "POST" and request.POST.get("what") == "creator":
        profile = get_object_or_404(creators.visible(), pk=int(request.POST.get("id", "0") or 0))
        on = request.POST.get("on") == "1"
        creators.set_featured_creator(profile, on, request.POST.get("note", ""), actor_id=actor_id)
        messages.success(
            request, _("It is the featured creator now.") if on else _("Featured creator removed.")
        )
        return redirect(reverse("catalog:featured") + "#creator")
    if request.method == "POST":
        product = get_object_or_404(services.public(), pk=int(request.POST.get("id", "0") or 0))
        on = request.POST.get("on") == "1"
        if request.POST.get("what") == "pick":
            services.set_picked(product, on, actor_id=actor_id)
            messages.success(
                request, _("It is a discovery of the week now.") if on else _("Removed from the discoveries.")
            )
        else:
            services.set_featured(product, on, actor_id=actor_id)
            messages.success(
                request, _("It is the highlight of Explore now.") if on else _("Highlight removed.")
            )
        return redirect("catalog:featured")
    live = services.public().select_related("creator").order_by("-featured_at", "-published_at", "-pk")[:60]
    picked = set(services.picked().values_list("pk", flat=True))
    for product in live:
        product.is_picked = product.pk in picked  # type: ignore[attr-defined]
    chosen = explore.featured()
    star = creators.featured_creator()
    return render(
        request,
        "catalog/featured.html",
        {
            "people": list(creators.directory().filter(pk__in=services.public().values("creator_id"))[:60]),
            "star": star,
            "star_automatic": star is not None and star.featured_at is None,
            "active": "featured",
            "products": live,
            "current": chosen,
            "automatic": chosen and not chosen.featured_at,
            "picked_count": len(picked),
            "picked_min": PICKED_MIN,
        },
    )
