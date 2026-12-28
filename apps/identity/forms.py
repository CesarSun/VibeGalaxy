from __future__ import annotations

from typing import Any

from allauth.account.forms import SignupForm as AllauthSignupForm
from allauth.core import context
from django import forms
from django.urls import reverse
from django.utils.html import format_html
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _

from apps.identity import services
from apps.identity.adapters import invite_code
from apps.identity.flags import signup_invite_only


def _link(name: str, text: str) -> str:
    return format_html(
        '<a href="{}" target="_blank" rel="noopener">{}<span class="vg-sr"> ({})</span></a>',
        reverse(name),
        text,
        gettext("opens in a new tab"),
    )


class SignupForm(AllauthSignupForm):
    """During the beta, the e-mail must be the one the invite was sent to (D-066).
    The terms and privacy policy must be accepted; the version is kept on the account (D-091)."""

    accept = forms.BooleanField(
        required=True, error_messages={"required": _("Accept the terms of use to create the account.")}
    )

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.fields["accept"].label = format_html(
            gettext("I have read and accept the {terms} and the {privacy}."),
            terms=_link("core:terms", gettext("Terms of use")),
            privacy=_link("core:privacy", gettext("Privacy policy")),
        )
        # The terms box goes just before the button.
        self.order_fields([*(name for name in self.fields if name != "accept"), "accept"])
        if signup_invite_only() and not self.is_bound:
            invite = services.find_usable_invite(invite_code(context.request))
            if invite is not None:
                self.fields["email"].initial = invite.email

    def clean_email(self) -> str:
        email = str(super().clean_email())
        if signup_invite_only():
            invite = services.find_usable_invite(invite_code(context.request))
            if invite is None or invite.email != email.strip().lower():
                raise forms.ValidationError(_("Use the e-mail address that received the invite."))
        return email
