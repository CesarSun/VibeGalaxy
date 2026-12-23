"""E-F4.2 part 2 screens (D-081 item 4): ask for a correction or removal, follow the answer and,
for the team, correct a live page.

The form and the answer work without an account. Nothing here is ever cached.
"""

from __future__ import annotations

from typing import Any

from allauth.account.adapter import get_adapter
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import Http404, HttpRequest, HttpResponse, HttpResponseBase
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import get_language
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from apps.catalog import needs, requests, services
from apps.catalog.models import (
    DESCRIPTION_MAX,
    DESCRIPTION_MIN,
    NAME_MAX,
    NEED_OTHER_MAX,
    TAGLINE_MAX,
    Product,
)
from apps.catalog.views import error_text, need_groups, posted_needs
from apps.core import backoffice
from apps.identity.models import User

FIRST_TOPIC = {"fix": "wrong", "remove": "creator"}
FIX_FIELDS = ("name", "tagline", "description", "price_model", "link")


@never_cache
@require_http_methods(["GET", "POST"])
def ask(request: HttpRequest, slug: str) -> HttpResponseBase:
    products = services.public().select_related("creator").prefetch_related("translations", "media")
    product = get_object_or_404(products, slug=slug)
    user = request.user if isinstance(request.user, User) else None
    values = {
        "topic": FIRST_TOPIC.get(request.GET.get("about", ""), ""),
        "text": "",
        "evidence": "",
        "email": "",
    }
    errors: dict[str, str] = {}
    if request.method == "POST":
        values = {key: request.POST.get(key, "") for key in values}
        try:
            if request.POST.get("website"):  # people never see this field; robots fill it in
                raise services.PublishRefused("try_again")
            report = requests.send(
                product,
                values["topic"],
                values["text"],
                evidence=values["evidence"],
                user=user,
                email=values["email"],
                ip="" if user is not None else get_adapter().get_client_ip(request),
                language=get_language() or "en",
            )
        except services.PublishRefused as error:
            errors[error.field or "form"] = error_text(error)
        else:
            return redirect("catalog:request", token=requests.token_of(report))
    context = {
        "product": product,
        "card": services.card(product),
        "values": values,
        "errors": errors,
        "topics": [
            {"value": key, "label": topic.label, "help": topic.help, "checked": key == values["topic"]}
            for key, topic in requests.TOPICS.items()
        ],
        "text_max": requests.TEXT_MAX,
    }
    return render(request, "catalog/ask.html", context, status=200 if not errors else 422)


@never_cache
@require_http_methods(["GET", "POST"])
def follow(request: HttpRequest, token: str) -> HttpResponseBase:
    """The answer to one request. The signed address is the key: it opens only this request."""
    report = requests.by_token(token)
    if report is None:
        raise Http404
    if request.method == "POST":
        try:
            requests.contest(report, request.POST.get("text", ""))
        except services.PublishRefused as error:
            messages.error(request, error_text(error))
        else:
            messages.success(request, _("Contest sent. A person will review it."))
        return redirect("catalog:request", token=token)
    product = get_object_or_404(Product, pk=report.case.target_id)
    topic = requests.TOPICS.get(str(report.payload.get("topic", "")))
    context = {
        "report": report,
        "topic": requests.topic_label(report),
        "days": topic.days if topic is not None else 7,
        "answer": requests.answer(report),
        "name": product.name,
        "page_url": reverse("catalog:product", args=[product.slug])
        if product.status == Product.Status.PUBLISHED
        else "",
        "follow_url": request.build_absolute_uri(request.path),
    }
    response: HttpResponse = render(request, "catalog/request.html", context)
    response["Referrer-Policy"] = "no-referrer"  # the address itself opens the request
    return response


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def fix(request: HttpRequest, pk: int) -> HttpResponseBase:
    if not backoffice.can(request.user, "moderate") or not isinstance(request.user, User):
        raise PermissionDenied
    products = services.public().select_related("creator").prefetch_related("translations", "links")
    product = get_object_or_404(products, pk=pk)
    case = request.GET.get("case", "")
    back = reverse("moderation:queue") + (f"?id={case}" if case.isdecimal() else "")
    text = services.original(product)
    values = {
        "name": product.name,
        "tagline": text.tagline,
        "description": text.description,
        "price_model": product.price_model,
        "link": product.official_url,
    }
    chosen, other = needs.answers(product), product.need_other
    errors: dict[str, str] = {}
    if request.method == "POST":
        values = {key: request.POST.get(key, "") for key in FIX_FIELDS}
        chosen, other = posted_needs(request, product.format)
        try:
            changes = requests.Fix(**values, needs=chosen, need_other=other)
            changed = requests.fix(product, changes, actor=request.user)
        except services.PublishRefused as error:
            errors[error.field or "form"] = error_text(error)
        else:
            done = _("Page corrected. Now answer the request.") if changed else _("Nothing changed.")
            messages.success(request, done)
            return redirect(back)
    context: dict[str, Any] = {
        "active": "moderation",
        "product": product,
        "official": product.publication_mode == Product.Mode.OFFICIAL,
        "values": values,
        "errors": errors,
        "prices": Product.Price.choices,
        "need_groups": need_groups(chosen, other, product.format, only=True),
        "need_other_max": NEED_OTHER_MAX,
        "back": back,
        "name_max": NAME_MAX,
        "tagline_max": TAGLINE_MAX,
        "description_min": DESCRIPTION_MIN,
        "description_max": DESCRIPTION_MAX,
    }
    return render(request, "catalog/fix.html", context, status=200 if not errors else 422)
