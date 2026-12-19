from __future__ import annotations

from django.conf import settings
from django.http import HttpRequest, HttpResponse, HttpResponseBase, HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse
from django.utils import translation
from django.views.decorators.cache import never_cache

from apps.core.http import public_page

_PUBLIC_CODES = {code for code, _name in settings.PUBLIC_LANGUAGES}


@never_cache
def root_redirect(request: HttpRequest) -> HttpResponseBase:
    """`/` -> `/<language>/` from the language cookie or Accept-Language. Never cached."""
    language = translation.get_language_from_request(request)
    if language not in _PUBLIC_CODES:
        language = settings.LANGUAGE_CODE
    with translation.override(language):
        return HttpResponseRedirect(reverse("core:hello"))


@public_page
def hello(request: HttpRequest) -> HttpResponse:
    """Technical proof page for E-F3.2 (i18n, hreflang, cache rule). Not the product UI."""
    return render(request, "core/hello.html", {"creations": 3})
