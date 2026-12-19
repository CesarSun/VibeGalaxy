"""MFA for privileged roles (RF-ID-05, docs/06-seguranca.md §3).

Staff, superusers and curator/moderator/admin members may reach privileged areas (today: the
Django admin) only from a session that signed in with a second factor. Without MFA set up they
are sent to set it up; with MFA but a session that skipped it, they must sign in again.
Only privileged paths are inspected, so public pages never touch the session (cache rule).
"""

from __future__ import annotations

import re
from collections.abc import Callable
from urllib.parse import urlencode

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import logout
from django.http import HttpRequest, HttpResponseBase, HttpResponseRedirect
from django.urls import reverse
from django.utils.translation import gettext as _

from apps.identity import services

PRIVILEGED_PREFIXES = ("/admin/",)
# Administration area under the language prefix: /<lang>/manage/...
PRIVILEGED_AREA = re.compile(r"^/[a-z]{2}(?:-[a-z]{2})?/manage/")
_ALLOWED_ADMIN_PATHS = ("/admin/login/", "/admin/logout/")


class PrivilegedMfaMiddleware:
    def __init__(self, get_response: Callable[[HttpRequest], HttpResponseBase]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponseBase:
        path = request.path
        if not settings.MFA_ENABLED:  # local development only; prod requires MFA (settings)
            return self.get_response(request)
        privileged = path.startswith(PRIVILEGED_PREFIXES) or PRIVILEGED_AREA.match(path)
        if privileged and not path.startswith(_ALLOWED_ADMIN_PATHS):
            redirect = self._check(request)
            if redirect is not None:
                return redirect
        return self.get_response(request)

    def _check(self, request: HttpRequest) -> HttpResponseBase | None:
        user = request.user
        if not services.is_privileged(user):
            return None
        if not services.has_mfa(user):
            messages.warning(
                request, _("Your role requires two-factor authentication. Set it up to continue.")
            )
            return HttpResponseRedirect(reverse("mfa_activate_totp"))
        if not services.session_used_mfa(request):
            logout(request)
            return HttpResponseRedirect(f"{reverse('account_login')}?{urlencode({'next': request.path})}")
        return None
