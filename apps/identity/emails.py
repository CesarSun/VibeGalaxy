"""Product e-mails owned by identity (E-F3.5). Registered with notifications at startup."""

from __future__ import annotations

from typing import Any

from django.conf import settings
from django.urls import reverse
from django.utils import translation

from apps.notifications.services import EmailNotSendable, register_email


def invite_url(code: str, language: str) -> str:
    with translation.override(language):
        path = reverse("account_signup")
    return f"{settings.SITE_URL}{path}?invite={code}"


def _invite_context(context: dict[str, Any]) -> dict[str, Any]:
    from apps.identity.models import BetaInvite

    invite = BetaInvite.objects.filter(pk=int(context.get("invite_id") or 0)).first()
    if invite is None or not invite.is_usable:
        raise EmailNotSendable("invite no longer usable")
    return {"invite_url": invite_url(invite.code, invite.language), "expires_at": invite.expires_at}


def install() -> None:
    register_email("identity/invite", _invite_context)
