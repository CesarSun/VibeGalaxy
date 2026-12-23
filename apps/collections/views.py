"""Collections tab (Magazine, D-048), a collection (Playlist, D-052) and the team's editing (E-F4.8)."""

from __future__ import annotations

from typing import Any

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import Http404, HttpRequest, HttpResponse, HttpResponseBase, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import get_language, gettext_lazy
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods

from apps.catalog import services as catalog
from apps.catalog.models import Product
from apps.collections import services
from apps.collections.models import DESCRIPTION_MAX, NOTE_MAX, TITLE_MAX, Collection
from apps.core.http import public_page
from apps.identity.models import User

ERRORS = {
    "required": gettext_lazy("Fill this in."),
    "too_long": gettext_lazy("Too long."),
    "empty": gettext_lazy("Add at least one live creation before publishing."),
    "covers": gettext_lazy("The cover already has 4 creations. Take one out first."),
    "already": gettext_lazy("This creation is already in the collection."),
    "full": gettext_lazy("The collection is full."),
    "not_found": gettext_lazy("This creation is not on the site."),
    "not_published": gettext_lazy("Publish the collection first."),
    "invalid": gettext_lazy("Something went wrong. Try again."),
    "forbidden": gettext_lazy("Only the team can do this."),
}


def _user(request: HttpRequest) -> User:
    if not isinstance(request.user, User):
        raise TypeError("signed-in user expected")
    return request.user


def _fetch(request: HttpRequest) -> bool:
    """Called by the page script (stays on the page) rather than by a plain form."""
    return request.headers.get("X-Requested-With") == "fetch"


def _back(request: HttpRequest, default: str) -> str:
    target = request.POST.get("next") or request.GET.get("next") or ""
    return target if target.startswith("/") and not target.startswith("//") else default


# --- Public ----------------------------------------------------------------------------------------


@public_page
@require_GET
def index(request: HttpRequest) -> HttpResponse:
    collections = services.listed()
    top = services.featured(collections)
    rest = [c for c in collections if c != top]
    modes = len(collections) >= services.MODES_FROM
    view = request.GET.get("view", "gallery")
    view = view if modes and view in services.MODES else "gallery"
    kind, posts = services.trending()
    return render(
        request,
        "collections/index.html",
        {
            "nav": "colecoes",
            "top": services.cards([top])[0] if top else None,
            "top_text": services.text(top).description if top else "",
            "cards": services.cards(rest),
            "total": len(collections),
            "modes": modes,
            "view": view,
            "views": [
                ("gallery", _("Gallery")),
                ("list", _("List")),
                ("feed", _("Feed")),
                ("compact", _("Compact")),
            ],
            "trend_kind": kind,
            "posts": posts,
        },
    )


@public_page
@require_GET
def page(request: HttpRequest, slug: str) -> HttpResponse:
    collection = get_object_or_404(services.public().prefetch_related("translations"), slug=slug)
    rows = services.items(collection)
    formats = sorted({card["format"] for _row, card in rows})
    chosen = request.GET.get("format", "")
    shown = [(row, card) for row, card in rows if not chosen or card["format"] == chosen]
    others = [c for c in services.listed() if c.pk != collection.pk][:4]
    card = services.cards([collection])[0]
    return render(
        request,
        "collections/page.html",
        {
            "nav": "colecoes",
            "collection": collection,
            "text": services.text(collection),
            "card": card,
            "rows": shown,
            "formats": [("", _("All"))] + [(f, dict(Product.Format.choices).get(f, f)) for f in formats],
            "chosen": chosen,
            "others": services.cards(others),
            "share_url": request.build_absolute_uri(reverse("collections:page", args=[slug])),
        },
    )


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def follow(request: HttpRequest, slug: str) -> HttpResponseBase:
    """Without the page script: a small page that confirms. With it: answered in place."""
    collection = get_object_or_404(Collection.objects.prefetch_related("translations"), slug=slug)
    user = _user(request)
    if request.method == "POST":
        try:
            on = services.toggle_follow(user, collection)
        except services.CollectionRefused as error:
            raise Http404 from error
        if _fetch(request):
            return JsonResponse({"on": on, "followers": services.followers(collection)})
        messages.success(request, _("You follow this collection.") if on else _("You stopped following it."))
        return redirect(_back(request, reverse("collections:page", args=[slug])))
    following = services.followed_slugs(user, [slug]) == [slug]
    return render(
        request,
        "collections/follow.html",
        {"collection": collection, "text": services.text(collection), "following": following},
    )


# --- The team --------------------------------------------------------------------------------------


def _team(request: HttpRequest) -> User:
    user = _user(request)
    if not services.can_edit(user):
        raise PermissionDenied
    return user


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def manage(request: HttpRequest) -> HttpResponseBase:
    actor = _team(request)
    errors: dict[str, str] = {}
    title = description = ""
    if request.method == "POST":
        title, description = request.POST.get("title", ""), request.POST.get("description", "")
        try:
            made = services.create(actor, title, description, language=get_language() or "en")
        except services.CollectionRefused as error:
            errors[error.field or "title"] = str(ERRORS.get(error.code, ERRORS["invalid"]))
        else:
            return redirect("collections:edit", slug=made.slug)
    rows = [
        {"collection": c, "text": services.text(c), "count": c.items.count()} for c in services.editable()
    ]
    return render(
        request,
        "collections/manage.html",
        {
            "active": "collections",
            "rows": rows,
            "errors": errors,
            "title": title,
            "description": description,
            "title_max": TITLE_MAX,
            "description_max": DESCRIPTION_MAX,
        },
        status=422 if errors else 200,
    )


def _act(request: HttpRequest, collection: Collection, actor: User) -> str:
    """One change per click; returns the message to show."""
    action = request.POST.get("action", "")
    item = int(request.POST.get("item", "0") or 0)
    if action == "text":
        services.save_text(
            collection, actor, request.POST.get("title", ""), request.POST.get("description", "")
        )
        return _("Saved.")
    if action == "add":
        product = get_object_or_404(catalog.public(), pk=int(request.POST.get("product", "0") or 0))
        services.add(collection, actor, product, request.POST.get("note", ""))
        return _("Added.")
    if action == "item":
        services.edit_item(
            collection, actor, item, request.POST.get("note", ""), request.POST.get("cover") == "1"
        )
        return _("Saved.")
    if action in ("up", "down"):
        services.move(collection, actor, item, -1 if action == "up" else 1)
        return ""
    if action == "remove":
        services.remove(collection, actor, item)
        return _("Taken out.")
    if action in ("published", "hidden", "draft"):
        services.set_status(collection, actor, action)
        return {
            "published": _("Published."),
            "hidden": _("Taken off the site."),
            "draft": _("Back to draft."),
        }[action]
    if action in ("feature", "unfeature"):
        services.set_featured(collection, actor, action == "feature")
        return _("Saved.")
    raise services.CollectionRefused("invalid")


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def edit(request: HttpRequest, slug: str) -> HttpResponseBase:
    actor = _team(request)
    collection = get_object_or_404(services.editable(), slug=slug)
    if request.method == "POST":
        try:
            note = _act(request, collection, actor)
        except services.CollectionRefused as error:
            messages.error(request, str(ERRORS.get(error.code, ERRORS["invalid"])))
        else:
            if note:
                messages.success(request, note)
        anchor = f"#item-{request.POST.get('item')}" if request.POST.get("item") else ""
        return redirect(reverse("collections:edit", args=[slug]) + anchor)
    rows: list[dict[str, Any]] = []
    items = []
    for item in collection.items.select_related("product").order_by("position", "pk"):
        product = item.product
        live = catalog.public().filter(pk=product.pk).exists()
        items.append(item)
        rows.append({"item": item, "name": product.name, "slug": product.slug, "live": live})
    words = request.GET.get("q", "")
    found = services.search_products(words, [i.product_id for i in items])
    context: dict[str, Any] = {
        "active": "collections",
        "collection": collection,
        "text": services.text(collection),
        "rows": rows,
        "words": words,
        "found": found,
        "title_max": TITLE_MAX,
        "description_max": DESCRIPTION_MAX,
        "note_max": NOTE_MAX,
        "covers": sum(1 for i in items if i.is_cover),
    }
    return render(request, "collections/edit.html", context)


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def add_to(request: HttpRequest, product_slug: str) -> HttpResponseBase:
    """ "Add to a collection", reached from the page of a creation (team only)."""
    actor = _team(request)
    product = get_object_or_404(catalog.public(), slug=product_slug)
    if request.method == "POST":
        collection = get_object_or_404(services.editable(), pk=int(request.POST.get("collection", "0") or 0))
        try:
            services.add(collection, actor, product, request.POST.get("note", ""))
        except services.CollectionRefused as error:
            messages.error(request, str(ERRORS.get(error.code, ERRORS["invalid"])))
        else:
            messages.success(request, _("Added to “%(name)s”.") % {"name": services.text(collection).title})
        return redirect("collections:add_to", product_slug=product_slug)
    rows = [
        {
            "collection": c,
            "text": services.text(c),
            "has": c.items.filter(product=product).exists(),
        }
        for c in services.editable()
    ]
    return render(
        request,
        "collections/add_to.html",
        {"active": "collections", "product": product, "rows": rows, "note_max": NOTE_MAX},
    )
