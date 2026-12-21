"""E-F4.1 screens (D-079): welcome, edit profile, contest, public profile, Creators directory.

Public pages (`profile`, `directory`) follow the cache rule: identical for everyone, no
session or user. What only the owner sees on them is fetched afterwards (`owner_state`).
"""

from __future__ import annotations

from typing import Any

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import Http404, HttpRequest, HttpResponse, HttpResponseBase, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.translation import get_language, gettext_lazy, pgettext_lazy
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from apps.core.http import public_page
from apps.creators import services
from apps.creators.models import (
    BIO_MAX,
    DISPLAY_NAME_MAX,
    HANDLE_MAX,
    LOCATION_MAX,
    MAX_LINKS,
    CreatorProfile,
)
from apps.identity import services as identity
from apps.identity.models import User

ERRORS = {
    "invalid": gettext_lazy("Use 3 to 30 characters: lowercase letters, numbers and _."),
    "reserved": gettext_lazy("This address is reserved. Choose another one."),
    "taken": gettext_lazy("This address is already in use. Choose another one."),
    "required": gettext_lazy("Fill in this field."),
    "too_long": gettext_lazy("This text is too long."),
    "invalid_link": gettext_lazy("Enter a valid link, for example https://example.com."),
    "photo_invalid": gettext_lazy("This file is not a photo we can read. Use JPG, PNG or WebP."),
    "photo_too_big": gettext_lazy("This photo is too big. Use one of up to 5 MB."),
    "too_many_links": gettext_lazy("At most 6 links."),
    "classification_locked": gettext_lazy(
        "Moderation corrected your classification. You can contest it below."
    ),
    "inactive": gettext_lazy("This profile is suspended."),
    "forbidden": gettext_lazy("You cannot edit this profile."),
    "already_appealed": gettext_lazy("You already contested this correction."),
    "nothing_to_contest": gettext_lazy("There is nothing to contest."),
}

# Criteria shown on the classification cards (RF-CLS-02, D-079 item 3).
CLASS_HELP = {
    "solo": gettext_lazy("One person is responsible for the work."),
    "indie_team": gettext_lazy("2 to 10 people, not controlled by a large business group."),
    "startup": gettext_lazy("A registered company that presents itself as a startup."),
    "oss_community": gettext_lazy("A project governed by a community or a foundation."),
    "established": gettext_lazy("An established brand, a listed company or part of a large group."),
}
FILTER_LABELS = {
    "all": pgettext_lazy("creators filter", "All"),
    "independent": gettext_lazy("Independent"),
    "solo": gettext_lazy("Solo creators"),
    "indie_team": gettext_lazy("Indie teams"),
    "startup": gettext_lazy("Startups"),
    "oss_community": gettext_lazy("Open source communities"),
    "established": gettext_lazy("Established companies"),
}
PER_PAGE = 24


def _user(request: HttpRequest) -> User:
    if not isinstance(request.user, User):
        raise Http404
    return request.user


def _error(error: services.ProfileRefused) -> str:
    return str(ERRORS.get(error.code, _("This change is not allowed.")))


def _limits() -> dict[str, int]:
    return {
        "name_max": DISPLAY_NAME_MAX,
        "handle_max": HANDLE_MAX,
        "bio_max": BIO_MAX,
        "location_max": LOCATION_MAX,
        "links_max": MAX_LINKS,
    }


def _address_prefix(request: HttpRequest) -> str:
    """'site/pt-br/' shown before '@' in the address field."""
    return _public_url(request, "x").split("://", 1)[-1].removesuffix("@x/")


def _public_url(request: HttpRequest, handle: str) -> str:
    return request.build_absolute_uri(reverse("creators:profile", args=[handle]))


# --- Welcome (signed in) --------------------------------------------------------------------------


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def welcome(request: HttpRequest) -> HttpResponseBase:
    user = _user(request)
    profile = services.ensure_personal_profile(user)
    values = {"display_name": profile.display_name, "handle": profile.handle or ""}
    errors: dict[str, str] = {}
    if request.method == "POST":
        if request.POST.get("action") == "skip":
            identity.mark_onboarded(user)
            messages.info(request, _("No problem. You can finish your profile any time, here in My account."))
            return redirect("identity:account")
        values = {
            "display_name": request.POST.get("display_name", ""),
            "handle": request.POST.get("handle", ""),
        }
        try:
            profile = services.set_identity(profile, values["display_name"], values["handle"], actor=user)
        except services.ProfileRefused as error:
            errors[error.field or "form"] = _error(error)
        else:
            identity.mark_onboarded(user)
            messages.success(request, _("Your profile is ready."))
            return redirect("identity:account")
    suggestions = services.suggest_handles(values["display_name"]) if values["display_name"] else []
    return render(
        request,
        "creators/welcome.html",
        {
            "values": values,
            "errors": errors,
            "suggestions": suggestions,
            "address_prefix": _address_prefix(request),
            **_limits(),
        },
    )


@never_cache
@login_required
@require_GET
def handle_check(request: HttpRequest) -> JsonResponse:
    """Instant feedback while typing the address. The form validates again on submit."""
    profile = services.personal_profile(request.user)
    problem = services.handle_problem(request.GET.get("h", ""), profile)
    return JsonResponse({"ok": problem is None, "message": "" if problem is None else str(ERRORS[problem])})


# --- Edit profile (signed in) ---------------------------------------------------------------------


def _class_cards(current: str) -> list[dict[str, Any]]:
    return [
        {
            "value": value,
            "label": CreatorProfile.Classification(value).label,
            "help": CLASS_HELP[value],
            "checked": value == current,
        }
        for value in services.DECLARABLE
    ]


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def edit(request: HttpRequest) -> HttpResponseBase:
    user = _user(request)
    profile = services.ensure_personal_profile(user)
    locked = profile.classification_source == CreatorProfile.ClassificationSource.MODERATION
    values: dict[str, Any] = {
        "display_name": profile.display_name,
        "handle": profile.handle or "",
        "bio": profile.bio,
        "location": profile.location,
        "links": [link["url"] for link in profile.links],
        "classification": profile.classification,
    }
    errors: dict[str, str] = {}
    if request.method == "POST":
        values = {
            "display_name": request.POST.get("display_name", ""),
            "handle": request.POST.get("handle", ""),
            "bio": request.POST.get("bio", ""),
            "location": request.POST.get("location", ""),
            "links": [url for url in request.POST.getlist("links")[: MAX_LINKS + 1]],
            "classification": profile.classification
            if locked
            else request.POST.get("classification") or None,
        }
        upload = request.FILES.get("photo")
        try:
            photo = services.clean_photo(upload) if upload else None
            profile = services.update_profile(
                profile,
                services.ProfileChanges(
                    display_name=values["display_name"],
                    handle=values["handle"],
                    bio=values["bio"],
                    location=values["location"],
                    links=tuple(values["links"]),
                    classification=None if locked else values["classification"],
                ),
                actor=user,
                language=get_language() or "",
            )
            if photo is not None or (request.POST.get("remove_photo") and profile.avatar):
                services.set_photo(profile, photo, actor=user)
        except services.ProfileRefused as error:
            errors[error.field or "form"] = _error(error)
        else:
            identity.mark_onboarded(user)
            messages.success(request, _("Profile saved."))
            return redirect("creators:edit")
    link_rows = list(values["links"]) + [""] * (MAX_LINKS - len(values["links"]))
    return render(
        request,
        "creators/edit.html",
        {
            "profile": profile,
            "values": values,
            "link_rows": link_rows[:MAX_LINKS],
            "errors": errors,
            "classes": _class_cards(values["classification"] or ""),
            "locked": locked,
            "contest": services.contest_state(profile),
            "public_url": _public_url(request, profile.handle) if profile.handle else "",
            "address_prefix": _address_prefix(request),
            **_limits(),
        },
    )


@never_cache
@login_required
@require_POST
def contest(request: HttpRequest) -> HttpResponseBase:
    user = _user(request)
    profile = services.ensure_personal_profile(user)
    try:
        services.contest_classification(profile, request.POST.get("text", ""), actor=user)
    except services.ProfileRefused as error:
        messages.error(request, _error(error))
    else:
        messages.success(
            request, _("Contest sent. Moderation will review it and you will be told the result.")
        )
    return redirect("creators:edit")


@never_cache
@require_GET
def owner_state(request: HttpRequest) -> JsonResponse:
    """What only the owner sees on a public profile, fetched after the page loads."""
    profile, _old = services.find_by_handle(request.GET.get("h", ""))
    if profile is None or not services.can_edit(request.user, profile):
        return JsonResponse({"owner": False})
    return JsonResponse({"owner": True})


# --- Public pages --------------------------------------------------------------------------------


@public_page
@require_GET
def profile(request: HttpRequest, handle: str) -> HttpResponseBase:
    found, current = services.find_by_handle(handle)
    if found is None and current:
        return redirect("creators:profile", handle=current, permanent=True)
    if found is None:
        raise Http404
    if found.handle != handle:  # canonical address is lower case
        return redirect("creators:profile", handle=found.handle, permanent=True)
    links = [{"url": link["url"], "label": services.link_label(link)} for link in found.links]
    return render(
        request,
        "creators/profile.html",
        {
            "profile": found,
            "links": links,
            "has_content": services.has_public_content(found),
            "independent": found.classification in services.INDEPENDENT,
            "nav": "criadores",
        },
    )


@public_page
@require_GET
def directory(request: HttpRequest) -> HttpResponse:
    key = request.GET.get("f", "all")
    if key not in services.FILTERS:
        key = "all"
    page = Paginator(services.directory(key), PER_PAGE).get_page(request.GET.get("page"))
    cards: list[dict[str, Any]] = [
        {
            "url": reverse("creators:profile", args=[p.handle]),
            "name": p.display_name,
            "photo": p.avatar.url if p.avatar else "",
            "classification": p.classification,
            "summary": p.bio,
            "works": [],
        }
        for p in page.object_list
    ]
    return render(
        request,
        "creators/directory.html",
        {
            "page": page,
            "cards": cards,
            "filter": key,
            "filters": [(k, FILTER_LABELS[k]) for k in services.FILTERS],
            "nav": "criadores",
        },
    )
