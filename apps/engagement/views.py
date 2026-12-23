"""Save and recommend from the page of a creation (E-F4.8).

The public page comes from the cache and carries no form token, so the page script sends these
with the token of the person's cookie and stays on the page. Without the script, or signed out,
the buttons lead here: a small page that asks to sign in and confirms.
"""

from __future__ import annotations

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponseBase, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import get_language, gettext_lazy
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from apps.catalog import services as catalog
from apps.engagement import services
from apps.engagement.models import TEXT_MAX, TEXT_MIN
from apps.identity.models import User

ERRORS = {
    "own": gettext_lazy("You can't recommend what you made."),
    "length": gettext_lazy("Write between 10 and 280 letters."),
    "removed": gettext_lazy("The team removed your recommendation of this creation."),
    "not_found": gettext_lazy("This creation is not on the site."),
}


def _user(request: HttpRequest) -> User:
    if not isinstance(request.user, User):
        raise TypeError("signed-in user expected")
    return request.user


def _fetch(request: HttpRequest) -> bool:
    return request.headers.get("X-Requested-With") == "fetch"


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def save(request: HttpRequest, slug: str) -> HttpResponseBase:
    product = get_object_or_404(catalog.public(), slug=slug)
    user = _user(request)
    if request.method == "POST":
        on = services.toggle_saved(user, product)
        if _fetch(request):
            return JsonResponse({"on": on})
        messages.success(
            request, _("Saved. It is in “Saved”, in your account.") if on else _("Removed from Saved.")
        )
        return redirect("catalog:product", slug=slug)
    saved = services.saved_slugs(user, [slug]) == [slug]
    return render(request, "engagement/save.html", {"product": product, "saved": saved})


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def recommend(request: HttpRequest, slug: str) -> HttpResponseBase:
    product = get_object_or_404(catalog.public(), slug=slug)
    user = _user(request)
    found = services.mine(user, product)
    text = found.text if found else ""
    error = ""
    if request.method == "POST":
        if request.POST.get("action") == "withdraw":
            services.withdraw(user, product)
            if _fetch(request):
                return JsonResponse({"ok": True, "status": "", "message": _("Recommendation removed.")})
            messages.success(request, _("Recommendation removed."))
            return redirect("catalog:product", slug=slug)
        text = request.POST.get("text", "")
        try:
            rec = services.recommend(user, product, text, get_language() or "en")
        except services.EngagementRefused as refused:
            error = str(ERRORS.get(refused.code, ERRORS["not_found"]))
            if _fetch(request):
                return JsonResponse({"ok": False, "message": error}, status=422)
        else:
            note = (
                _("Thank you! The team checks it before it appears.")
                if rec.status == rec.Status.PENDING
                else _("Thank you! Your recommendation is on the page.")
            )
            if _fetch(request):
                return JsonResponse({"ok": True, "status": rec.status, "message": note})
            messages.success(request, note)
            return redirect(reverse("catalog:product", args=[slug]) + "#recommend")
    return render(
        request,
        "engagement/recommend.html",
        {
            "product": product,
            "text": text,
            "found": found,
            "error": error,
            "own": catalog.is_own(user, product),
            "text_min": TEXT_MIN,
            "text_max": TEXT_MAX,
        },
        status=422 if error else 200,
    )
