"""Retoque final, blocks 3 and 4 (D-095): "Most recommended" order, Share, link previews, tab icon and
error pages."""

# ruff: noqa: F811 - pytest fixtures imported from test_publish

from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import Any

import pytest
from django.core.files.base import ContentFile
from django.template.loader import render_to_string
from django.test import Client
from PIL import Image

from apps.catalog import explore
from apps.catalog.models import ProductMedia
from apps.catalog.tests.test_publish import ana, html_of, live, moderator  # noqa: F401 - fixtures
from apps.creators import services as creators
from apps.creators.tests.test_profiles import url
from apps.engagement import services as engagement
from apps.engagement.tests.test_engagement import GOOD, reader
from apps.identity.models import User

pytestmark = pytest.mark.django_db


def test_most_recommended_order(ana: User, moderator: User) -> None:
    older = live(ana, moderator, "https://older.example/", name="Older one")
    live(ana, moderator, "https://newer.example/", name="Newer one")
    assert [c["name"] for c in explore.results(explore.parse({})).cards][:2] == ["Newer one", "Older one"]
    engagement.recommend(reader(), older, GOOD)
    ordered = explore.results(explore.parse({"sort": "recommended"})).cards
    assert [c["name"] for c in ordered][:2] == ["Older one", "Newer one"]
    page = html_of(Client().get(url("catalog:explore"), {"sort": "recommended"}))
    assert "Order: Most recommended" in page


def test_product_page_shares_and_has_a_preview(
    ana: User, moderator: User, settings: Any, tmp_path: Path
) -> None:
    settings.MEDIA_ROOT = tmp_path
    work = live(ana, moderator, "https://gastos.example/", name="Gastos")
    page = html_of(Client().get(url("catalog:product", work.slug)))
    assert "data-vg-share" in page
    assert "https://wa.me/?text=Gastos%20http" in page
    assert '<meta property="og:title" content="Gastos">' in page
    assert "core/share.png" in page  # no cover yet: the site's own picture
    assert Client().get(url("catalog:share_image", work.slug)).status_code == 404

    out = BytesIO()
    Image.new("RGB", (1280, 800), "teal").save(out, "WEBP")
    media = ProductMedia(product=work, position=0)
    media.file.save("cover.webp", ContentFile(out.getvalue()))
    page = html_of(Client().get(url("catalog:product", work.slug)))
    assert url("catalog:share_image", work.slug) in page
    response = Client().get(url("catalog:share_image", work.slug))
    assert response["Content-Type"] == "image/jpeg"
    assert Image.open(BytesIO(response.content)).size == (1200, 630)


def test_profile_and_collections_share(ana: User, moderator: User) -> None:
    live(ana, moderator, "https://gastos.example/")
    profile = creators.personal_profile(ana)
    assert profile is not None
    handle = profile.handle
    page = html_of(Client().get(url("creators:profile", handle)))
    assert "data-vg-share" in page
    assert '<meta property="og:type" content="website">' in page


def test_tab_icon_and_error_pages(settings: Any) -> None:
    settings.DEBUG = False
    page = html_of(Client().get(url("catalog:explore")))
    assert "core/favicon.svg" in page
    assert Client().get("/favicon.ico").status_code == 302
    missing = Client().get("/en/this-page-is-not-here/")
    assert missing.status_code == 404
    assert "This page does not exist" in html_of(missing)
    assert "Go to Explore" in html_of(missing)
    assert "Something went wrong on our side" in render_to_string("500.html")
