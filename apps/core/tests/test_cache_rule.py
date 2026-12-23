"""Proof of the HTML cache rule (docs/04-arquitetura.md §6): public HTML is identical for
everyone, never sets cookies, never varies on Cookie, and is safe for a shared CDN cache."""

from __future__ import annotations

import logging

import pytest
from django.contrib.auth import get_user_model
from django.http import HttpRequest, HttpResponse, HttpResponseBase
from django.middleware.csrf import get_token
from django.test import Client
from django.urls import path

from apps.core.http import CDN_MAX_AGE, public_page


def _assert_cacheable(response: HttpResponseBase) -> None:
    assert response.cookies == {}
    assert "Set-Cookie" not in str(response.serialize_headers())
    assert "cookie" not in response.get("Vary", "").lower()
    cache_control = response["Cache-Control"]
    assert "public" in cache_control
    assert f"s-maxage={CDN_MAX_AGE}" in cache_control


@pytest.mark.django_db  # the entrance (Explore) reads the catalog
@pytest.mark.parametrize("prefix", ["/en/", "/pt-br/", "/es/"])
def test_anonymous_public_page_is_cacheable(client: Client, prefix: str) -> None:
    _assert_cacheable(client.get(prefix))


@pytest.mark.django_db
def test_signed_in_user_gets_the_same_cacheable_html(client: Client) -> None:
    anonymous = client.get("/pt-br/")
    user = get_user_model().objects.create_user(email="cache-test@example.test", password="x" * 16)
    client.force_login(user)
    signed_in = client.get("/pt-br/")
    _assert_cacheable(signed_in)
    assert signed_in.content == anonymous.content
    assert b"cache-test" not in signed_in.content


# A deliberately broken "public" page, to prove the guard catches mistakes.
@public_page
def _touches_session(request: HttpRequest) -> HttpResponse:
    request.session["seen"] = True
    return HttpResponse("oops")


@public_page
def _uses_csrf(request: HttpRequest) -> HttpResponse:
    return HttpResponse(get_token(request))


urlpatterns = [path("session/", _touches_session), path("csrf/", _uses_csrf)]


@pytest.mark.django_db
@pytest.mark.urls(__name__)
@pytest.mark.parametrize("url", ["/session/", "/csrf/"])
def test_guard_refuses_to_cache_pages_with_cookies(
    client: Client, url: str, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.ERROR, logger="apps.core.http"):
        response = client.get(url)
    assert response.cookies  # the mistake happened...
    cache_control = response["Cache-Control"]
    assert "public" not in cache_control  # ...but the CDN will not share it
    assert "private" in cache_control
    assert "no-store" in cache_control
    assert "served uncached" in caplog.text
