"""HTML cache rule for public pages (docs/04-arquitetura.md §6).

Public HTML is identical for everyone, so the CDN may cache it: no session, CSRF token or
messages on public pages. `public_page` marks a view as cacheable; `PublicCacheGuardMiddleware`
runs after every other middleware and refuses to let a response be cached if it ended up
setting a cookie or varying on Cookie. Such a response is served `private, no-store` and the
mistake is logged, so it is fixed instead of leaking one person's page to others.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from functools import wraps

from django.http import HttpRequest, HttpResponseBase
from django.utils.cache import add_never_cache_headers, has_vary_header, patch_cache_control

logger = logging.getLogger(__name__)

BROWSER_MAX_AGE = 60
CDN_MAX_AGE = 300  # 60-300 s per docs/04-arquitetura.md §6; no purge needed.


def public_page[**P](view: Callable[P, HttpResponseBase]) -> Callable[P, HttpResponseBase]:
    @wraps(view)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> HttpResponseBase:
        response = view(*args, **kwargs)
        patch_cache_control(response, public=True, max_age=BROWSER_MAX_AGE, s_maxage=CDN_MAX_AGE)
        return response

    return wrapper


def _is_public(response: HttpResponseBase) -> bool:
    return "public" in response.get("Cache-Control", "").replace(" ", "").split(",")


class PublicCacheGuardMiddleware:
    def __init__(self, get_response: Callable[[HttpRequest], HttpResponseBase]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponseBase:
        response = self.get_response(request)
        if _is_public(response) and (response.cookies or has_vary_header(response, "Cookie")):
            logger.error("Public page set a cookie or varied on Cookie; served uncached: %s", request.path)
            del response["Cache-Control"]
            add_never_cache_headers(response)
        return response
