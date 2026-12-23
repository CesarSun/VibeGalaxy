"""E-F4.2 part 3 screens (D-081 items 5 and 6, D-083): the team's page in "My account", the
invitations, and "Verify" next to the links of a profile. Signed in only; never cached.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpRequest, HttpResponseBase
from django.shortcuts import redirect, render
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from apps.creators import services, teams
from apps.creators.models import DISPLAY_NAME_MAX, HANDLE_MAX, CreatorMembership, CreatorProfile
from apps.creators.views import address_prefix, current_user, error_text, my_profile, public_url, target
from apps.identity.models import User

Role = CreatorMembership.Role

ROLE_HELP = {
    Role.OWNER: gettext_lazy("can do everything"),
    Role.ADMIN: gettext_lazy("invites, edits and publishes"),
    Role.MEMBER: gettext_lazy("shows up in the team, doesn't edit"),
}


def _team(user: User, pk: int) -> tuple[CreatorProfile, str]:
    """404 for whoever is not in it: says nothing about teams of other people."""
    found = teams.of(user).filter(profile_id=pk).first()
    if found is None:
        raise Http404
    return found.profile, found.role


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def create(request: HttpRequest) -> HttpResponseBase:
    user = current_user(request)
    values = {"display_name": "", "handle": ""}
    errors: dict[str, str] = {}
    refused = teams.why_not_create(user)
    if refused:
        messages.info(request, error_text(services.ProfileRefused(refused)))
        return redirect("creators:welcome" if refused == "profile_first" else "identity:account")
    if request.method == "POST":
        values = {key: request.POST.get(key, "") for key in values}
        try:
            team = teams.create(user, values["display_name"], values["handle"])
        except services.ProfileRefused as error:
            errors[error.field or "form"] = error_text(error)
        else:
            messages.success(request, _("Team created. Now invite who works with you."))
            return redirect("creators:team", pk=team.pk)
    return render(
        request,
        "creators/team_new.html",
        {
            "values": values,
            "errors": errors,
            "address_prefix": address_prefix(request),
            "name_max": DISPLAY_NAME_MAX,
            "handle_max": HANDLE_MAX,
        },
    )


@never_cache
@login_required
@require_GET
def team(request: HttpRequest, pk: int) -> HttpResponseBase:
    return _page(request, pk, {}, {"handle": "", "role": "member"})


def _page(request: HttpRequest, pk: int, errors: dict[str, str], values: dict[str, str]) -> HttpResponseBase:
    user = current_user(request)
    found, mine = _team(user, pk)
    people: list[dict[str, Any]] = [
        {
            "pk": m.pk,
            "profile": getattr(m.user, "personal_profile", None),
            "me": m.user_id == user.pk,
            "role_label": m.get_role_display(),
            "help": ROLE_HELP[Role(m.role)],
            "is_admin": m.role == Role.ADMIN,
            "can_change": mine == Role.OWNER and m.role != Role.OWNER,
            "can_remove": m.user_id != user.pk and teams.may_remove(mine, m.role),
        }
        for m in teams.members(found)
    ]
    manages = mine in teams.MANAGERS
    return render(
        request,
        "creators/team.html",
        {
            "team": found,
            "people": people,
            "invites": teams.invites(found) if manages else [],
            "manages": manages,
            "owner": mine == Role.OWNER,
            "public_url": public_url(request, found.handle) if found.handle else "",
            "errors": errors,
            "values": values,
        },
    )


@never_cache
@login_required
@require_POST
def invite(request: HttpRequest, pk: int) -> HttpResponseBase:
    user = current_user(request)
    found, _role = _team(user, pk)
    values = {"handle": request.POST.get("handle", "")[:80], "role": request.POST.get("role", "member")}
    try:
        teams.invite(found, values["handle"], values["role"], actor=user)
    except services.ProfileRefused as error:
        return _page(request, pk, {error.field or "form": error_text(error)}, values)
    messages.success(request, _("Invitation sent. The person shows up in the team after accepting it."))
    return redirect("creators:team", pk=pk)


def _do(request: HttpRequest, action: Callable[[], object], done: str) -> bool:
    try:
        action()
    except services.ProfileRefused as error:
        messages.error(request, error_text(error))
        return False
    messages.success(request, done)
    return True


@never_cache
@login_required
@require_POST
def cancel_invite(request: HttpRequest, pk: int, invite_id: int) -> HttpResponseBase:
    user = current_user(request)
    found, _role = _team(user, pk)
    _do(request, lambda: teams.cancel_invite(found, invite_id, actor=user), _("Invitation cancelled."))
    return redirect("creators:team", pk=pk)


@never_cache
@login_required
@require_POST
def member(request: HttpRequest, pk: int, membership_id: int) -> HttpResponseBase:
    user = current_user(request)
    found, _role = _team(user, pk)
    if request.POST.get("action") == "remove":
        _do(request, lambda: teams.remove(found, membership_id, actor=user), _("Removed from the team."))
    else:
        role = request.POST.get("role", "")
        _do(request, lambda: teams.set_role(found, membership_id, role, actor=user), _("Role changed."))
    return redirect("creators:team", pk=pk)


@never_cache
@login_required
@require_POST
def leave(request: HttpRequest, pk: int) -> HttpResponseBase:
    user = current_user(request)
    found, _role = _team(user, pk)
    if _do(request, lambda: teams.leave(found, actor=user), _("You left the team.")):
        return redirect("identity:account")
    return redirect("creators:team", pk=pk)


@never_cache
@login_required
@require_POST
def close(request: HttpRequest, pk: int) -> HttpResponseBase:
    user = current_user(request)
    found, _role = _team(user, pk)
    if request.POST.get("confirm") != "yes":
        messages.error(request, _("Tick the box to confirm."))
    elif _do(request, lambda: teams.close(found, actor=user), _("The team was closed.")):
        return redirect("identity:account")
    return redirect("creators:team", pk=pk)


@never_cache
@login_required
@require_POST
def answer(request: HttpRequest, invite_id: int) -> HttpResponseBase:
    user = current_user(request)
    accept = request.POST.get("answer") == "accept"
    try:
        found = teams.answer(user, invite_id, accept=accept)
    except services.ProfileRefused as error:
        messages.error(request, error_text(error))
        return redirect("identity:account")
    if accept:
        messages.success(request, _("You are in the team now."))
        return redirect("creators:team", pk=found.pk)
    messages.info(request, _("Invitation declined. You don't show up in the team."))
    return redirect("identity:account")


# --- Verified site (D-081 item 6) -----------------------------------------------------------------


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def site(request: HttpRequest, pk: int | None = None) -> HttpResponseBase:
    user = current_user(request)
    profile = my_profile(user, pk)
    url = request.GET.get("url", "")
    found = services.site_of(profile, url)
    if found is None:
        raise Http404
    problem = ""
    if request.method == "POST":
        try:
            if request.POST.get("action") == "remove":
                services.remove_site_badge(profile, url, actor=user)
                messages.success(request, _("Badge removed."))
            else:
                services.verify_site(profile, url, actor=user)
                messages.success(request, _("Site verified. The badge already shows on the profile."))
        except services.ProfileRefused as error:
            problem = error_text(error)
        else:
            return redirect(target("edit", pk))
    return render(
        request,
        "creators/site.html",
        {"profile": profile, "site": found, "problem": problem, "edit_url": target("edit", pk)},
    )
