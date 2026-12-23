"""E-mails about the review of a creation. The outbox keeps only ids."""

from __future__ import annotations

from typing import Any

from django.conf import settings
from django.urls import reverse

from apps.moderation import services as moderation
from apps.notifications.services import EmailNotSendable, register_email


def _context(context: dict[str, Any]) -> dict[str, Any]:
    from apps.catalog.models import Product

    product = Product.objects.filter(pk=int(context.get("product_id") or 0)).first()
    case = moderation.Case.objects.filter(pk=int(context.get("case_id") or 0)).first()
    if product is None or case is None:
        raise EmailNotSendable("creation no longer exists")
    path = reverse("catalog:detail", args=[product.pk])
    page = reverse("catalog:product", args=[product.slug]) if product.slug else path
    return {
        "name": product.name,
        "url": f"{settings.SITE_URL}{path}",
        "page_url": f"{settings.SITE_URL}{page}",
        "reason": case.get_decision_reason_display(),
        "note": case.decision_note,
        "appeal": case.appeal_of_id is not None,
        "official": product.publication_mode == Product.Mode.OFFICIAL,
    }


def _corrected(context: dict[str, Any]) -> dict[str, Any]:
    from apps.catalog.models import Product

    product = Product.objects.filter(pk=int(context.get("product_id") or 0), status="published").first()
    if product is None:
        raise EmailNotSendable("page is not live")
    path = reverse("catalog:product", args=[product.slug])
    return {"name": product.name, "url": f"{settings.SITE_URL}{path}"}


def _request_answer(context: dict[str, Any]) -> dict[str, Any]:
    from apps.catalog import requests
    from apps.catalog.models import Product
    from apps.moderation.models import Report

    report = Report.objects.select_related("case").filter(pk=int(context.get("report_id") or 0)).first()
    product = Product.objects.filter(pk=report.case.target_id).first() if report is not None else None
    if report is None or product is None:
        raise EmailNotSendable("request no longer exists")
    found = requests.answer(report)
    if found.case is None:
        raise EmailNotSendable("request has no answer")
    path = reverse("catalog:request", args=[requests.token_of(report)])
    return {
        "name": product.name,
        "url": f"{settings.SITE_URL}{path}",
        "accepted": found.state == "accepted",
        "can_contest": found.state == "refused",
        "removal": report.kind == Report.Kind.REMOVAL_REQUEST,
        "reason": found.case.get_decision_reason_display(),
        "note": found.case.decision_note,
    }


def install() -> None:
    register_email("catalog/published", _context)
    register_email("catalog/needs_changes", _context)
    register_email("catalog/removed", _context)
    register_email("catalog/quarantined", _context)
    register_email("catalog/back_online", _context)
    register_email("catalog/corrected", _corrected)
    register_email("catalog/request_answer", _request_answer)
