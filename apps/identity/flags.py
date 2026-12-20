"""Feature flags owned by identity (E-F3.5)."""

from __future__ import annotations

from django.conf import settings
from django.utils.translation import gettext_lazy as _

from apps.core import flags

SIGNUP_INVITE_ONLY = flags.register(
    flags.Flag(
        key="signup_invite_only",
        default=lambda: bool(settings.SIGNUP_INVITE_ONLY),
        label=_("Sign-up only with an invite"),
        help=_("On during the closed beta. Off = anyone can create an account."),
    )
)


def signup_invite_only() -> bool:
    return flags.is_enabled(SIGNUP_INVITE_ONLY.key)
