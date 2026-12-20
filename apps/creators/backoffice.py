"""Administration: public profiles (D-079 item 7). The team corrects a classification; the
correction is a decided moderation case, so the creator can contest it."""

from __future__ import annotations

from collections.abc import Callable
from functools import wraps
from typing import Any

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpRequest, HttpResponse, HttpResponseBase
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from apps.core import backoffice as registry
from apps.creators import services
from apps.creators.models import CreatorProfile
from apps.identity.models import User

View = Callable[..., HttpResponseBase]
CAPABILITY = "moderate"
PER_PAGE = 50


def install() -> None:
    registry.register(
        registry.Section(
            "profiles", gettext_lazy("Public profiles"), 35, CAPABILITY, "creators_backoffice:profiles"
        )
    )


def _capability(view: View) -> View:
    @wraps(view)
    def wrapper(request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponseBase:
        if not registry.can(request.user, CAPABILITY):
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return never_cache(login_required(wrapper))


@_capability
def profiles(request: HttpRequest) -> HttpResponse:
    query = request.GET.get("q", "").strip()
    selected = None
    if request.GET.get("id", "").isdigit():
        selected = CreatorProfile.objects.filter(pk=int(request.GET["id"])).first()
    rows = CreatorProfile.objects.exclude(status=CreatorProfile.Status.ANONYMIZED).order_by("-created_at")
    if query:
        term = query.lstrip("@#")
        match = Q(handle__icontains=term) | Q(display_name__icontains=term)
        if term.isdigit():
            match |= Q(pk=int(term)) | Q(personal_user_id=int(term))
        rows = rows.filter(match)
    page = Paginator(rows, PER_PAGE).get_page(request.GET.get("page"))
    context: dict[str, Any] = {"active": "profiles", "page": page, "query": query, "selected": selected}
    if selected is not None:
        context["contest"] = services.contest_state(selected)
        context["classes"] = CreatorProfile.Classification.choices
    return render(request, "creators/backoffice/profiles.html", context)


@_capability
@require_POST
def classification(request: HttpRequest, pk: int) -> HttpResponseBase:
    profile = get_object_or_404(CreatorProfile, pk=pk)
    target = f"{reverse('creators_backoffice:profiles')}?id={profile.pk}"
    if request.POST.get("confirm") != "yes":
        messages.error(request, _("Tick the box to confirm."))
        return redirect(target)
    if not isinstance(request.user, User):
        raise PermissionDenied
    try:
        services.correct_classification(
            profile,
            request.POST.get("classification", ""),
            actor=request.user,
            note=request.POST.get("note", "")[:500],
        )
    except services.ProfileRefused as error:
        if error.code == "unchanged":
            messages.error(request, _("The profile already has this classification."))
        else:
            messages.error(request, _("This action is not allowed."))
    else:
        messages.success(request, _("Classification corrected. The creator can contest it."))
    return redirect(target)
