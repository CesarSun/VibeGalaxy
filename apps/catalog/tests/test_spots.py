"""Top of Explore (D-095): rotating highlight, house spaces, edited with the pencil, with undo."""

# ruff: noqa: F811 - pytest fixtures imported from test_publish

from __future__ import annotations

import datetime
from io import BytesIO
from pathlib import Path
from typing import Any

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from django.utils import timezone
from PIL import Image

from apps.catalog import spots
from apps.catalog.models import Product, Spot, SpotVersion
from apps.catalog.tests.test_publish import ana, html_of, live, moderator  # noqa: F401 - fixtures
from apps.creators.tests.test_profiles import account, client_for, url
from apps.identity.models import User

pytestmark = pytest.mark.django_db


def picture() -> SimpleUploadedFile:
    out = BytesIO()
    Image.new("RGB", (1600, 900), "teal").save(out, "PNG")
    return SimpleUploadedFile("banner.png", out.getvalue(), content_type="image/png")


def explore_html() -> str:
    response = Client().get(url("catalog:explore"))
    assert response.status_code == 200
    return html_of(response)


@pytest.fixture
def work(ana: User, moderator: User) -> Product:
    return live(ana, moderator, "https://gastos.example/")


def test_without_slides_the_top_shows_the_automatic_highlight_and_fixed_messages(work: Product) -> None:
    top = spots.top()
    assert [s["title"] for s in top["slides"]] == [work.name]
    assert top["automatic_id"] == work.pk
    assert [h["title"] for h in top["houses"]] == ["Collections", "Show your creation"]
    html = explore_html()
    assert "data-vg-carousel" in html
    assert "data-vg-team hidden" in html  # the pencil is in the page, shown only through /me/
    assert "data-vg-prev" not in html  # one slide: no arrows


def test_curator_builds_the_highlight_and_undoes_a_change(
    work: Product, settings: Any, tmp_path: Path
) -> None:
    settings.MEDIA_ROOT = tmp_path
    team = client_for(account("cur@example.test", "curator"))
    assert team.get(url("catalog:spots")).status_code == 200
    team.post(
        url("catalog:spot_new") + f"?product={work.pk}",
        {"product": work.pk, "text_en": "Our pick.", "active": "yes"},
    )
    response = team.post(
        url("catalog:spot_new"),
        {"title_en": "Spreadsheet week", "url": "/en/collections/", "image": picture(), "active": "yes"},
    )
    assert response.status_code == 302
    own = Spot.objects.get(titles__en="Spreadsheet week")
    assert own.image.name.endswith(".webp")
    assert own.position == 2
    top = spots.top()
    assert [s["title"] for s in top["slides"]] == [work.name, "Spreadsheet week"]
    assert top["slides"][0]["text"] == "Our pick."
    assert top["slides"][0]["label"] == "Team pick"
    assert top["automatic_id"] is None
    html = explore_html()
    assert "data-vg-next" in html
    assert "Spreadsheet week" in html

    team.post(
        url("catalog:spot", own.pk), {"title_en": "Changed", "url": "/en/collections/", "active": "yes"}
    )
    assert spots.pick(Spot.objects.get(pk=own.pk).titles) == "Changed"
    team.post(url("catalog:spot_undo", own.pk))
    own.refresh_from_db()
    assert spots.pick(own.titles) == "Spreadsheet week"
    assert own.image
    assert not SpotVersion.objects.filter(spot=own).exists()

    team.post(url("catalog:spots"), {"id": own.pk, "to": "up"})
    assert spots.top()["slides"][0]["title"] == "Spreadsheet week"
    team.post(url("catalog:spot_delete", own.pk))
    assert not Spot.objects.filter(pk=own.pk).exists()


def test_house_space_dates_and_checks(work: Product) -> None:
    team = client_for(account("cur@example.test", "curator"))
    response = team.post(
        url("catalog:spot_house", 2), {"title_en": "Ad", "url": "javascript:alert(1)", "active": "yes"}
    )
    assert response.status_code == 422
    tomorrow = timezone.localdate() + datetime.timedelta(days=1)
    team.post(
        url("catalog:spot_house", 2),
        {
            "title_en": "Week of games",
            "url": "https://example.com/",
            "starts_on": tomorrow.isoformat(),
            "active": "yes",
        },
    )
    assert Spot.objects.get(place="house", position=2)
    assert spots.top()["houses"][1]["title"] == "Show your creation"  # not on air yet
    Spot.objects.filter(place="house").update(starts_on=None)
    house = spots.top()["houses"][1]
    assert house["title"] == "Week of games"
    assert house["external"]
    assert team.post(url("catalog:spot_house", 3), {}).status_code == 403


def test_only_the_team_edits_the_top(work: Product, ana: User) -> None:
    assert client_for(ana).get(url("catalog:spots")).status_code == 403
    assert (
        client_for(account("mod2@example.test", "moderator")).get(url("catalog:spot_house", 1)).status_code
        == 403
    )
    assert (
        client_for(account("adm@example.test", "admin")).get(url("catalog:spot_house", 1)).status_code == 200
    )


def test_news_line_and_welcome_strip(work: Product) -> None:
    html = explore_html()
    assert "Updated today" in html
    assert "1 new this week" in html
    assert "data-vg-welcome" in html
    assert "data-vg-guest" in html  # hidden by the page script for signed-in people
    Product.objects.filter(pk=work.pk).update(published_at=timezone.now() - datetime.timedelta(days=9))
    html = explore_html()
    assert "Updated on" in html
    assert "new this week" not in html
    response = Client().get(url("catalog:explore"), {"q": "gastos"})
    assert "data-vg-welcome" not in html_of(response)
    assert "vg-pulse" not in html_of(response)
