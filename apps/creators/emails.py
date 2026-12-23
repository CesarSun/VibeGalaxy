"""E-mails about teams. The outbox keeps only ids; people's texts never go in them, only the
address (@name), so an invitation can't carry a message or a link of whoever sent it."""

from __future__ import annotations

from typing import Any

from django.conf import settings
from django.urls import reverse

from apps.notifications.services import EmailNotSendable, register_email


def _invite(context: dict[str, Any]) -> dict[str, Any]:
    from apps.creators.models import TeamInvite

    invite = (
        TeamInvite.objects.select_related("profile")
        .filter(pk=int(context.get("invite_id") or 0), status=TeamInvite.Status.PENDING)
        .first()
    )
    if invite is None or not invite.profile.handle:
        raise EmailNotSendable("invitation no longer open")
    team = reverse("creators:profile", args=[invite.profile.handle])
    return {
        "team": f"@{invite.profile.handle}",
        "admin": invite.role == "admin",
        "team_url": f"{settings.SITE_URL}{team}",
        "url": f"{settings.SITE_URL}{reverse('identity:account')}#teams",
    }


def _inherited(context: dict[str, Any]) -> dict[str, Any]:
    from apps.creators.models import CreatorProfile

    team = CreatorProfile.objects.filter(pk=int(context.get("profile_id") or 0)).first()
    if team is None or not team.handle:
        raise EmailNotSendable("team no longer exists")
    path = reverse("creators:team", args=[team.pk])
    return {"team": f"@{team.handle}", "url": f"{settings.SITE_URL}{path}"}


def install() -> None:
    register_email("creators/team_invite", _invite)
    register_email("creators/team_inherited", _inherited)
