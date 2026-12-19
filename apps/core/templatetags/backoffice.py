"""Template helpers for the administration area. Use only on non-public pages (they read the
signed-in user, which would break the HTML cache rule on public pages)."""

from __future__ import annotations

from typing import Any

from django import template
from django.template.context import Context

from apps.core import backoffice

register = template.Library()


@register.simple_tag(takes_context=True)
def backoffice_sections(context: Context) -> list[backoffice.Section]:
    return backoffice.sections_for(context["request"].user)


@register.simple_tag(takes_context=True)
def backoffice_pending(context: Context) -> int:
    return backoffice.pending_total(context["request"].user)


@register.simple_tag(takes_context=True)
def can(context: Context, capability: str) -> bool:
    user: Any = context["request"].user
    return backoffice.can(user, capability)
