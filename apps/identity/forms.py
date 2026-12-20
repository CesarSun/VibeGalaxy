from __future__ import annotations

from allauth.account.forms import SignupForm as AllauthSignupForm
from allauth.core import context
from django import forms
from django.utils.translation import gettext_lazy as _

from apps.identity import services
from apps.identity.adapters import invite_code
from apps.identity.flags import signup_invite_only


class SignupForm(AllauthSignupForm):
    """During the beta, the e-mail must be the one the invite was sent to (D-066)."""

    def clean_email(self) -> str:
        email = str(super().clean_email())
        if signup_invite_only():
            invite = services.find_usable_invite(invite_code(context.request))
            if invite is None or invite.email != email.strip().lower():
                raise forms.ValidationError(_("Use the e-mail address that received the invite."))
        return email
