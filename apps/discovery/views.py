"""Counting from public pages (E-F4.5 part 2; docs/04-arquitetura.md §8.2).

Public pages come from the cache, so the server does not see them: the page itself sends a
small note (`/e/`) after it opens. Leaving for a creation goes through `/go/<slug>/`, which
counts the click and sends the person on. Neither sets a cookie or keeps the IP.
"""

from __future__ import annotations

from allauth.account.adapter import get_adapter
from django.http import (
    Http404,
    HttpRequest,
    HttpResponse,
    HttpResponseBase,
    HttpResponseRedirect,
    JsonResponse,
)
from django.shortcuts import get_object_or_404, redirect
from django.templatetags.static import static
from django.utils.cache import add_never_cache_headers, patch_cache_control
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from apps.catalog import services as catalog
from apps.collections import services as collections
from apps.engagement import services as engagement
from apps.events import services as events
from apps.identity.models import User
from apps.messaging import services as messaging

TO = {"main": "primary", "sales": "sales"}


def _visitor(request: HttpRequest) -> str | None:
    """Pseudonym of today, or None for robots and for whoever sends too much."""
    agent = request.headers.get("User-Agent", "")
    if events.is_robot(agent):
        return None
    who = events.visitor(get_adapter().get_client_ip(request) or "", agent)
    return who if events.allow(who) else None


@csrf_exempt  # sent by the page with navigator.sendBeacon; changes nothing anyone can see
@require_POST
def beacon(request: HttpRequest) -> HttpResponse:
    response = HttpResponse(status=204)
    add_never_cache_headers(response)
    if request.headers.get("Sec-Fetch-Site", "same-origin") not in ("same-origin", "none"):
        return response  # only our own pages count
    who = _visitor(request)
    if who is None:
        return response
    kind = request.POST.get("event", "")
    if kind == "view":
        slug = request.POST.get("target", "")[:90]
        found = catalog.public().filter(slug=slug).values_list("pk", flat=True).first()
        if found is not None:
            events.view(found, who)
    elif kind == "search":
        total = request.POST.get("n", "")
        language = request.POST.get("lang", "")
        if total.isdecimal():
            events.search(request.POST.get("q", ""), int(total), language, who)
    return response


@never_cache
@require_GET
def go(request: HttpRequest, slug: str) -> HttpResponseBase:
    """The address comes from the page of the creation, never from the link (no open redirect)."""
    product = get_object_or_404(catalog.public().prefetch_related("links"), slug=slug)
    to = request.GET.get("to", "main")
    link = catalog.link_of(product, TO.get(to, "primary"))
    if to == "sales" and link is None:
        raise Http404
    who = _visitor(request)
    if who is not None:
        events.click(product.pk, who, "sales" if to == "sales" else "main")
    return HttpResponseRedirect(link.url if link is not None else product.official_url)


def _list(value: str) -> list[str]:
    return [part for part in value.split(",") if part][:60]


@never_cache
@require_GET
def state(request: HttpRequest) -> JsonResponse:
    """What only this person sees on a cached public page: saved, followed, own recommendation,
    team buttons, conversations with news. Asked by the page script after the page opens
    (docs/04-arquitetura.md §6)."""
    user = request.user
    if not isinstance(user, User) or not user.is_authenticated:
        return JsonResponse({"signed_in": False})
    found: dict[str, object] = {
        "signed_in": True,
        "saved": engagement.saved_slugs(user, _list(request.GET.get("save", ""))),
        "following": collections.followed_slugs(user, _list(request.GET.get("follow", ""))),
        "team": collections.can_edit(user),
        "unread_talks": messaging.unread_count(user),
    }
    slug = request.GET.get("recommend", "")[:90]
    product = catalog.public().filter(slug=slug).first() if slug else None
    if product is not None:
        rec = engagement.mine(user, product)
        found["recommendation"] = {"text": rec.text, "status": rec.status} if rec else None
        found["own"] = catalog.is_own(user, product)
    return JsonResponse(found)


@require_GET
def favicon(request: HttpRequest) -> HttpResponseBase:
    """Browsers ask for /favicon.ico on their own (D-095); the pages point at the real files."""
    response = redirect(static("core/favicon-48.png"))
    patch_cache_control(response, public=True, max_age=86400)
    return response
