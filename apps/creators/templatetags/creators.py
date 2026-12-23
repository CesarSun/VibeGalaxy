"""Template helpers for profiles. Signed-in pages only (they read the user)."""

from __future__ import annotations

from typing import Any

from django import template

from apps.creators import services, teams
from apps.creators.models import CreatorMembership, CreatorProfile, TeamInvite
from apps.identity.models import User

register = template.Library()


@register.simple_tag
def profile_of(user: Any) -> CreatorProfile | None:
    """The account's personal profile (for "My account" and the administration)."""
    return services.personal_profile(user) if user is not None else None


@register.simple_tag
def teams_of(user: User) -> list[CreatorMembership]:
    return list(teams.of(user))


@register.simple_tag
def invites_for(user: User) -> list[TeamInvite]:
    return list(teams.invites_for(user))


@register.simple_tag
def may_create_team(user: User) -> bool:
    return teams.why_not_create(user) == ""


@register.filter
def profile_complete(profile: CreatorProfile | None) -> bool:
    return services.is_complete(profile)
