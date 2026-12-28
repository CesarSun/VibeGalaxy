"""allauth hooks: invite-only signup during the beta (D-066), UI language, no QR dependency."""

from __future__ import annotations

from typing import Any

from allauth.account.adapter import DefaultAccountAdapter
from django.conf import settings
from django.contrib.auth.models import AbstractBaseUser
from django.forms import BaseForm
from django.http import HttpRequest
from django.utils.translation import get_language

from apps.identity import services
from apps.identity.flags import signup_invite_only
from apps.identity.models import User

INVITE_SESSION_KEY = "vg_invite"
INVITE_QUERY_PARAM = "invite"


def invite_code(request: HttpRequest) -> str:
    """Invite from the link (?invite=...) or kept in the session while the person signs up."""
    code = request.GET.get(INVITE_QUERY_PARAM, "").strip()
    if code:
        request.session[INVITE_SESSION_KEY] = code
        return code
    return str(request.session.get(INVITE_SESSION_KEY, ""))


class AccountAdapter(DefaultAccountAdapter):
    def is_open_for_signup(self, request: HttpRequest) -> bool:
        if not signup_invite_only():
            return True
        return services.find_usable_invite(invite_code(request)) is not None

    def save_user(
        self, request: HttpRequest, user: AbstractBaseUser, form: BaseForm, commit: bool = True
    ) -> Any:
        if not isinstance(user, User):
            raise TypeError("unexpected user model")
        user.ui_language = get_language() or settings.LANGUAGE_CODE
        if form.cleaned_data.get("accept"):  # required by the signup form (D-091)
            services.note_terms_accepted(user, save=False)
        saved = super().save_user(request, user, form, commit=commit)
        if commit and signup_invite_only():
            services.consume_invite(invite_code(request), user)
            request.session.pop(INVITE_SESSION_KEY, None)
        return saved


if settings.MFA_ENABLED:
    from allauth.mfa.adapter import DefaultMFAAdapter
else:  # pragma: no cover - only without the optional MFA dependency
    DefaultMFAAdapter = object


# Placeholder shown where allauth would draw a QR code (that needs the extra `qrcode` package).
# People type the secret shown below it into their authenticator app instead.
_NO_QR_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1" viewBox="0 0 1 1" role="img"></svg>'
)


class MFAAdapter(DefaultMFAAdapter):
    def build_totp_svg(self, url: str) -> str:
        return _NO_QR_SVG


def user_display(user: Any) -> str:
    """How allauth names the person in its messages ("Signed in as ..."): the e-mail, which only they see."""
    return str(getattr(user, "email", "") or "")
