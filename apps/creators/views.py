"""E-F4.1 screens (D-079): welcome, edit profile, contest, public profile, Creators directory.

Public pages (`profile`, `directory`) follow the cache rule: identical for everyone, no
session or user. What only the owner sees on them is fetched afterwards (`owner_state`).
"""

from __future__ import annotations

from typing import Any
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import Http404, HttpRequest, HttpResponse, HttpResponseBase, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import get_language, gettext_lazy, pgettext_lazy
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from apps.core.http import public_page
from apps.creators import services, teams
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
    "profile_first": gettext_lazy("First choose your own name and address. Then you can create a team."),
    "one_team": gettext_lazy("You already have a team. Each person creates one."),
    "person_not_found": gettext_lazy("We didn't find a person with this address. Check it with them."),
    "already_member": gettext_lazy("This person is already in the team."),
    "already_invited": gettext_lazy("This person already has an open invitation."),
    "declined_recently": gettext_lazy("This person declined an invitation less than 30 days ago."),
    "team_full": gettext_lazy("A team has up to 20 people, open invitations included."),
    "too_many_invites": gettext_lazy("You sent 10 invitations today. Try again tomorrow."),
    "owner_only": gettext_lazy("Only the owner of the team can do this."),
    "owner_stays": gettext_lazy("The owner can't leave the team, only close it."),
    "changed": gettext_lazy("This was already changed. Check the page again."),
    "slow_down": gettext_lazy("Too many checks in a row. Try again in an hour."),
    "proof_not_found": gettext_lazy(
        "We opened the page but didn't find the code. Check that it was saved and published, then try "
        "again. Some sites take a few minutes to update."
    ),
    "proof_unreachable": gettext_lazy(
        "We couldn't open the page. Check that it is online and open to everyone."
    ),
    "proof_other_site": gettext_lazy(
        "This link leads to another site. Use the final address in your links and verify it."
    ),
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
MAKES_LABELS = {
    "software": pgettext_lazy("creators filter", "Apps"),
    "file": pgettext_lazy("creators filter", "Spreadsheets and files"),
    "game": pgettext_lazy("creators filter", "Games"),
    "book": pgettext_lazy("creators filter", "Books"),
    "many": pgettext_lazy("creators filter", "Several kinds"),
}


def current_user(request: HttpRequest) -> User:
    if not isinstance(request.user, User):
        raise Http404
    return request.user


def error_text(error: services.ProfileRefused) -> str:
    return str(ERRORS.get(error.code, _("This change is not allowed.")))


def _limits() -> dict[str, int]:
    return {
        "name_max": DISPLAY_NAME_MAX,
        "handle_max": HANDLE_MAX,
        "bio_max": BIO_MAX,
        "location_max": LOCATION_MAX,
        "links_max": MAX_LINKS,
    }


def address_prefix(request: HttpRequest) -> str:
    """'site/pt-br/' shown before '@' in the address field."""
    return public_url(request, "x").split("://", 1)[-1].removesuffix("@x/")


def public_url(request: HttpRequest, handle: str) -> str:
    return request.build_absolute_uri(reverse("creators:profile", args=[handle]))


def target(name: str, pk: int | None) -> str:
    """The same screens serve the personal profile and the teams (`team_<name>`)."""
    return reverse(f"creators:{name}") if pk is None else reverse(f"creators:team_{name}", args=[pk])


def my_profile(user: User, pk: int | None) -> CreatorProfile:
    if pk is None:
        return services.ensure_personal_profile(user)
    profile = services.editable_profiles(user).filter(pk=pk, kind=CreatorProfile.Kind.TEAM).first()
    if profile is None:
        raise Http404
    return profile


# --- Welcome (signed in) --------------------------------------------------------------------------


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def welcome(request: HttpRequest) -> HttpResponseBase:
    user = current_user(request)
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
            errors[error.field or "form"] = error_text(error)
        else:
            identity.mark_onboarded(user)
            messages.success(request, _("Your profile is ready."))
            back = request.GET.get("next", "")  # came from a draft that was missing the profile
            if url_has_allowed_host_and_scheme(back, {request.get_host()}, require_https=request.is_secure()):
                return redirect(back)
            return redirect("identity:account")
    suggestions = services.suggest_handles(values["display_name"]) if values["display_name"] else []
    return render(
        request,
        "creators/welcome.html",
        {
            "values": values,
            "errors": errors,
            "suggestions": suggestions,
            "address_prefix": address_prefix(request),
            "works": services.works_of([profile]).get(profile.pk, []),
            **_limits(),
        },
    )


@never_cache
@login_required
@require_GET
def handle_check(request: HttpRequest, pk: int | None = None) -> JsonResponse:
    """Instant feedback while typing the address. The form validates again on submit.
    `pk`: the team; 0 for one still being created."""
    profile = None if pk == 0 else my_profile(current_user(request), pk)
    problem = services.handle_problem(request.GET.get("h", ""), profile)
    return JsonResponse({"ok": problem is None, "message": "" if problem is None else str(ERRORS[problem])})


# --- Edit profile (signed in) ---------------------------------------------------------------------


def _link_rows(profile: CreatorProfile, urls: list[str], pk: int | None) -> list[dict[str, Any]]:
    """A saved link to a site of one's own gets "Verify" or its badge (D-081 item 6)."""
    rows = []
    for url in (urls + [""] * MAX_LINKS)[:MAX_LINKS]:
        site = services.site_of(profile, url)
        address = f"{target('site', pk)}?{urlencode({'url': url})}" if site is not None else ""
        rows.append({"url": url, "site": site, "site_url": address})
    return rows


def _class_cards(profile: CreatorProfile, current: str) -> list[dict[str, Any]]:
    return [
        {
            "value": value,
            "label": CreatorProfile.Classification(value).label,
            "help": CLASS_HELP[value],
            "checked": value == current,
        }
        for value in services.declarable(profile)
    ]


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def edit(request: HttpRequest, pk: int | None = None) -> HttpResponseBase:
    user = current_user(request)
    profile = my_profile(user, pk)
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
    if request.method == "POST" and request.POST.get("action") == "featured":
        chosen = request.POST.get("featured", "")
        try:
            services.set_featured_work(profile, int(chosen) if chosen.isdecimal() else None, actor=user)
        except services.ProfileRefused as error:
            messages.error(request, error_text(error))
        else:
            messages.success(request, _("Featured creation saved."))
        return redirect(target("edit", pk) + "#featured")
    if request.method == "POST" and request.POST.get("action") == "contact":
        by_email, on_site = request.POST.get("by_email") == "on", request.POST.get("on_site") == "on"
        try:
            services.set_contact(profile, by_email=by_email, on_site=on_site, actor=user)
        except services.ProfileRefused as error:
            messages.error(request, error_text(error))
        else:
            messages.success(request, _("Contact saved."))
        return redirect(target("edit", pk) + "#contact")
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
            errors[error.field or "form"] = error_text(error)
        else:
            if pk is None:
                identity.mark_onboarded(user)
            messages.success(request, _("Profile saved."))
            return redirect(target("edit", pk))
    return render(
        request,
        "creators/edit.html",
        {
            "profile": profile,
            "values": values,
            "link_rows": _link_rows(profile, list(values["links"]), pk),
            "errors": errors,
            "classes": _class_cards(profile, values["classification"] or ""),
            "locked": locked,
            "contest": services.contest_state(profile),
            "team": profile if pk is not None else None,
            "check_url": target("handle_check", pk),
            "contest_url": target("contest", pk),
            "public_url": public_url(request, profile.handle) if profile.handle else "",
            "address_prefix": address_prefix(request),
            "works": services.works_of([profile]).get(profile.pk, []),
            **_limits(),
        },
    )


@never_cache
@login_required
@require_POST
def contest(request: HttpRequest, pk: int | None = None) -> HttpResponseBase:
    user = current_user(request)
    profile = my_profile(user, pk)
    try:
        services.contest_classification(profile, request.POST.get("text", ""), actor=user)
    except services.ProfileRefused as error:
        messages.error(request, error_text(error))
    else:
        messages.success(
            request, _("Contest sent. Moderation will review it and you will be told the result.")
        )
    return redirect(target("edit", pk))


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
    links = []
    for link in found.links:
        site = services.site_of(found, link["url"])
        verified = site is not None and site.verified_at is not None
        links.append({"url": link["url"], "label": services.link_label(link), "verified": verified})
    works = services.works_of([found]).get(found.pk, [])
    top, rest = services.featured_and_rest(found, works)
    extras = services.profile_extras(found)
    tab = request.GET.get("tab", "")
    tab = tab if tab == "recommendations" and extras.get("recommendations") else "works"
    return render(
        request,
        "creators/profile.html",
        {
            "profile": found,
            "links": links,
            "members": teams.public_members(found),
            "works": works,
            "top": top,
            "rest": rest,
            "tab": tab,
            "independent": found.classification in services.INDEPENDENT,
            "nav": "criadores",
            **extras,
        },
    )


def _address(key: str, makes: str, page: int = 1) -> str:
    params = {k: v for k, v in (("makes", makes), ("f", "" if key == "all" else key)) if v}
    if page > 1:
        params["page"] = str(page)
    return f"{reverse('creators:directory')}?{urlencode(params)}" if params else reverse("creators:directory")


@public_page
@require_GET
def directory(request: HttpRequest) -> HttpResponse:
    key = request.GET.get("f", "all")
    if key not in services.FILTERS:
        key = "all"
    makes = request.GET.get("makes", "")
    makes = makes if makes in services.MAKES else ""
    page = Paginator(services.directory(key, makes), PER_PAGE).get_page(request.GET.get("page"))
    cards = services.cards(list(page.object_list))
    entrance = key == "all" and not makes and page.number == 1
    top = services.featured_creator() if entrance else None
    top_card = services.cards([top])[0] if top else None
    if top_card and top:
        top_card |= {
            "note": top.featured_note or top.bio,
            "works": services.works_of([top], limit=4).get(top.pk, []),
        }
    return render(
        request,
        "creators/directory.html",
        {
            "page": page,
            "cards": cards,
            "filter": key,
            "makes": makes,
            "top": top_card,
            "makes_links": [
                {"label": label, "url": _address(key, value), "on": makes == value}
                for value, label in (("", pgettext_lazy("creators filter", "All")), *MAKES_LABELS.items())
            ],
            "independent": {
                "url": _address("all" if key == "independent" else "independent", makes),
                "on": key == "independent",
            },
            "prev_url": _address(key, makes, page.previous_page_number()) if page.has_previous() else "",
            "next_url": _address(key, makes, page.next_page_number()) if page.has_next() else "",
            "nav": "criadores",
        },
    )
