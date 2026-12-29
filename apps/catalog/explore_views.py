"""Explore: the entrance of the site (E-F4.5 part 1). Public page under the cache rule."""

from __future__ import annotations

from typing import Any

from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.utils.translation import gettext as _
from django.views.decorators.http import require_GET

from apps.catalog import explore, services, spots
from apps.catalog.models import PLATFORMS, Product
from apps.core.http import public_page

NEEDS_SHOWN = 8


def _side(query: explore.Query) -> list[dict[str, Any]]:
    """Groups of the filter column (D-090): each option is a link that turns itself on or off."""

    def option(label: Any, on: bool, **change: Any) -> dict[str, Any]:
        return {"label": label, "on": on, "url": query.url(**change)}

    return [
        {
            "title": _("Filters"),
            "options": [
                option(_("Works in the browser"), query.browser, browser=not query.browser),
                option(_("Free"), query.price == "free", price="" if query.price == "free" else "free"),
                option(
                    _("Paid or supported"),
                    query.price == "paid",
                    price="" if query.price == "paid" else "paid",
                ),
                option(
                    _("Recommended by the community"), query.recommended, recommended=not query.recommended
                ),
                option(_("Open code"), query.open_source, open_source=not query.open_source),
                option(_("Only independent creators"), query.independent, independent=not query.independent),
            ],
        },
        {
            "title": _("Platform"),
            "options": [
                option(PLATFORMS[key], query.platform == key, platform="" if query.platform == key else key)
                for key in explore.DEVICE_PLATFORMS
            ],
        },
        {
            "title": _("Stage"),
            "options": [
                option(label, query.stage == key, stage="" if query.stage == key else key)
                for key, label in Product.Stage.choices
            ],
        },
    ]


@public_page
@require_GET
def explore_page(request: HttpRequest) -> HttpResponse:
    query = explore.parse(request.GET)
    entrance = not (query.q or query.filtered or query.page > 1)
    top = spots.top() if entrance else None
    found = explore.results(query, exclude=top["automatic_id"] if top else None)
    people = explore.people(query)
    need_options = explore.need_options()
    sorts = [
        *([("relevance", _("Most relevant"))] if query.q else []),
        ("recent", _("Newest")),
        ("recommended", _("Most recommended")),
        ("updated", _("Recently updated")),
    ]
    formats: list[dict[str, Any]] = [{"label": _("All"), "url": query.url(format=""), "on": not query.format}]
    formats += [
        {"label": label, "url": query.url(format=value), "on": query.format == value}
        for value, label in Product.Format.choices
    ]
    context: dict[str, Any] = {
        "nav": "explorar",
        "query": query,
        "formats": formats,
        "browser": {"url": query.url(browser=not query.browser), "on": query.browser},
        "pulse": explore.pulse() if not query.q else {},
        "welcome": entrance,
        "top": top if top and (top["slides"] or top["houses"]) else None,
        "shelves": services.explore_shelves() if entrance else [],
        # Counted by the page itself: the HTML comes from the cache (docs/04-arquitetura.md §8.2).
        "count_search": bool(query.q) and query.page == 1 and query.tab == "items",
        "found": found,
        "people": people,
        "guided": [{**row, "url": explore.Query(need=row["key"]).url()} for row in explore.guided(query.q)],
        "needs": need_options,
        "side": _side(query),
        "need_links": [
            {"label": label, "on": query.need == key, "url": query.url(need="" if query.need == key else key)}
            for key, label in need_options
        ],
        "sort_links": [
            {"label": label, "url": query.url(sort=key), "on": key == query.sorting} for key, label in sorts
        ],
        "sort_label": dict(sorts).get(query.sorting, ""),
        "needs_shown": NEEDS_SHOWN,
        "most_recommended": services.most_recommended(5),
        "active_filters": sum(
            bool(v)
            for v in (
                query.browser,
                query.need,
                query.price,
                query.open_source,
                query.stage,
                query.independent,
                query.platform,
                query.recommended,
            )
        ),
        "items_url": query.url(tab="items"),
        "people_url": query.url(tab="people"),
        "next_url": query.url(page=query.page + 1) if found.more else "",
        "prev_url": query.url(page=query.page - 1) if query.page > 1 else "",
        "clear_url": explore.Query(q=query.q).url(),
    }
    return render(request, "catalog/explore.html", context)
