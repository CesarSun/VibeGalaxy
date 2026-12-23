"""Administration: moderation queue, simple version (D-050 "inbox", D-081 item 7).

Works for any app: the owner of each target says what to show (`services.present`) and applies
the decision (`services.decide`). Also the list of blocked words and sites and the numbers on the
overview (E-F4.4).
"""

from __future__ import annotations

from collections.abc import Callable
from functools import wraps
from typing import Any

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpRequest, HttpResponse, HttpResponseBase
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST

from apps.core import backoffice as registry
from apps.moderation import services
from apps.moderation.models import BlockedEntry, ModerationCase

View = Callable[..., HttpResponseBase]
CAPABILITY = "moderate"
LIMIT = 100
Reason = ModerationCase.Reason
REJECT_REASONS = [c for c in Reason.choices if c[0] not in (Reason.MEETS_RULES, Reason.CREATOR_REQUEST)]
# Refusing a request about a page usually means that the page follows the rules.
REQUEST_REASONS = [
    c
    for c in Reason.choices
    if c[0] in (Reason.MEETS_RULES, Reason.INCOMPLETE, Reason.SPAM, Reason.OTHER_RULE)
]
REFUSALS = {
    "invalid": gettext_lazy("Choose a decision and a reason."),
    "invalid_transition": gettext_lazy("This case was already decided or taken back."),
    "changed": gettext_lazy("This case was already decided or taken back."),
    "own_item": gettext_lazy("You can't decide about something of your own. Ask another person in the team."),
    "duplicate": gettext_lazy("Another creation with the same link is already live or in review."),
    "invalid_site": gettext_lazy("Write only the site address, like golpe.example."),
    "too_short": gettext_lazy("Write at least 3 letters."),
    "too_long": gettext_lazy("Too long."),
    "already_listed": gettext_lazy("It is already on the list."),
}


def install() -> None:
    registry.register(
        registry.Section(
            "moderation",
            gettext_lazy("Moderation queue"),
            60,
            CAPABILITY,
            "moderation:queue",
            pending=lambda: services.queue().count(),
        )
    )
    registry.register(
        registry.Section(
            "blocklist", gettext_lazy("Blocked words and sites"), 61, CAPABILITY, "moderation:blocklist"
        )
    )
    registry.register_stats(CAPABILITY, _numbers)


def _numbers() -> list[registry.Stat]:
    found = services.numbers()
    stat = registry.Stat
    oldest = "—" if found.oldest_days is None else _("%(n)s d") % {"n": found.oldest_days}
    if found.oldest_days == 0:
        oldest = _("today")
    median = "—" if found.median_hours is None else _("%(n)s h") % {"n": round(found.median_hours)}
    if found.median_hours is not None and found.median_hours < 1:
        median = _("under 1 h")
    return [
        stat(_("Waiting in the queue"), str(found.waiting), "moderation:queue"),
        stat(_("Oldest case waiting"), oldest),
        stat(_("Time to decide (median, 30 days)"), median),
        stat(_("Requests and reports (7 days)"), str(found.requests_week)),
    ]


def _capability(view: View) -> View:
    @wraps(view)
    def wrapper(request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponseBase:
        if not registry.can(request.user, CAPABILITY):
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return never_cache(login_required(wrapper))


@_capability
def queue(request: HttpRequest) -> HttpResponse:
    waiting = services.queue()
    rows = [{"case": case, "about": services.present(case)} for case in waiting[:LIMIT]]
    selected = None
    if request.GET.get("id", "").isdecimal():
        selected = waiting.filter(pk=int(request.GET["id"])).first()
        if selected is None:
            messages.info(request, _("This case is no longer waiting."))
    context: dict[str, Any] = {
        "active": "moderation",
        "rows": rows,
        "total": waiting.count(),
        "selected": selected,
    }
    if selected is not None:
        context["about"] = services.present(selected)
        context["request_case"] = services.is_request(selected)
        context["reasons"] = REQUEST_REASONS if context["request_case"] else REJECT_REASONS
        context["reports"] = selected.reports.exclude(text="")
    return render(request, "moderation/queue.html", context)


@_capability
@require_POST
def decide(request: HttpRequest, pk: int) -> HttpResponseBase:
    case = get_object_or_404(services.queue(), pk=pk)
    decision, reason = request.POST.get("decision", ""), request.POST.get("reason", "")
    note = request.POST.get("note", "").strip()
    back = redirect("moderation:queue")
    back["Location"] += f"?id={case.pk}"
    approve = decision == ModerationCase.Decision.APPROVE
    is_request = services.is_request(case)
    reasons = dict(REQUEST_REASONS if is_request else REJECT_REASONS)
    if approve:
        about = services.present(case)
        reason = about.approve_reason
        if about.confirm and request.POST.get("confirm") != "yes":
            messages.error(request, _("Check it first and tick the box."))
            return back
    elif decision != ModerationCase.Decision.REJECT or reason not in reasons:
        messages.error(request, REFUSALS["invalid"])
        return back
    elif not note:
        ask = _("Explain the decision to the person.") if is_request else ""
        messages.error(request, ask or _("Write what the person needs to change."))
        return back
    try:
        services.decide(case, decision, reason, actor_id=int(request.user.pk or 0), note=note)
    except services.ModerationRefused as error:
        messages.error(request, REFUSALS.get(error.code, _("This action is not allowed.")))
        return back
    if approve:
        messages.success(request, _("Done. The person will be told.") if is_request else _("Approved."))
    else:
        messages.success(request, _("Refused. The person will see the reason."))
    return redirect("moderation:queue")


@_capability
@require_http_methods(["GET", "POST"])
def blocklist(request: HttpRequest) -> HttpResponse:
    kind = request.POST.get("kind", BlockedEntry.Kind.TERM)
    value, note, error = request.POST.get("value", ""), request.POST.get("note", ""), ""
    if request.method == "POST":
        try:
            services.add_blocked(kind, value, note=note, actor_id=int(request.user.pk or 0))
        except services.ModerationRefused as refused:
            error = str(REFUSALS.get(refused.code, REFUSALS["invalid"]))
        else:
            messages.success(request, _("Added. New cases will show it to the reviewer."))
            return redirect("moderation:blocklist")
    entries = BlockedEntry.objects.order_by("kind", "value")
    context = {
        "active": "blocklist",
        "groups": [
            {"kind": key, "label": label, "rows": [e for e in entries if e.kind == key]}
            for key, label in BlockedEntry.Kind.choices
        ],
        "kinds": BlockedEntry.Kind.choices,
        "kind": kind,
        "value": value,
        "note": note,
        "error": error,
        "value_max": services.VALUE_MAX,
    }
    return render(request, "moderation/blocklist.html", context, status=422 if error else 200)


@_capability
@require_POST
def unblock(request: HttpRequest, pk: int) -> HttpResponseBase:
    services.remove_blocked(get_object_or_404(BlockedEntry, pk=pk), actor_id=int(request.user.pk or 0))
    messages.success(request, _("Removed from the list."))
    return redirect("moderation:blocklist")
