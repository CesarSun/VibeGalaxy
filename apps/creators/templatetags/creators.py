"""Template helpers for profiles. Signed-in pages only (they read the user)."""

from __future__ import annotations

from typing import Any

from django import template

from apps.creators import services
from apps.creators.models import CreatorProfile

register = template.Library()


@register.simple_tag
def profile_of(user: Any) -> CreatorProfile | None:
    """The account's personal profile (for "My account" and the administration)."""
    return services.personal_profile(user) if user is not None else None


@register.filter
def profile_complete(profile: CreatorProfile | None) -> bool:
    return services.is_complete(profile)
