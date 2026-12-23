"""Administration: numbers of the day and searches that found nothing (E-F4.5 part 2)."""

from __future__ import annotations

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

from apps.core import backoffice as registry
from apps.discovery import beta
from apps.events import services as events

CAPABILITY = "curate"
DAYS = 30


def install() -> None:
    registry.register(
        registry.Section(
            "searches", gettext_lazy("Searches with no results"), 39, CAPABILITY, "insights:searches"
        )
    )
    registry.register(
        registry.Section("beta", gettext_lazy("Beta in numbers"), 12, "backoffice", "insights:beta")
    )
    registry.register_stats(CAPABILITY, _numbers)


def _numbers() -> list[registry.Stat]:
    found = events.numbers()
    stat = registry.Stat
    return [
        stat(_("Creation pages seen today"), str(found.views)),
        stat(_("Visits to the creators' sites today"), str(found.clicks)),
        stat(_("Searches today"), str(found.searches)),
        stat(_("Searches with no results today"), str(found.missed), "insights:searches"),
    ]


@never_cache
@login_required
@require_GET
def searches(request: HttpRequest) -> HttpResponse:
    if not registry.can(request.user, CAPABILITY):
        raise PermissionDenied
    return render(
        request,
        "discovery/searches.html",
        {"active": "searches", "rows": events.missed_searches(DAYS), "days": DAYS},
    )


@never_cache
@login_required
@require_GET
def beta_numbers(request: HttpRequest) -> HttpResponse:
    """The week's numbers, the exit criteria and the starting catalog (E-F4.7 part 2, D-091)."""
    if not registry.can(request.user, "backoffice"):
        raise PermissionDenied
    rows = beta.coverage()
    return render(
        request,
        "discovery/beta.html",
        {
            "active": "beta",
            "kpis": beta.kpis(),
            "criteria": beta.criteria(),
            "coverage": rows,
            "missing": sum(1 for row in rows if row.missing),
            "per_category": beta.PER_CATEGORY,
            "can_switch": registry.can(request.user, "manage_flags"),
        },
    )
