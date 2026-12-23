"""Example creations for the local database (panel button "Criar exemplos")."""

from __future__ import annotations

from io import StringIO

import pytest
from django.core.management import call_command
from django.test import Client

from apps.catalog import explore, services
from apps.catalog.models import Product
from apps.catalog.tests.test_publish import html_of
from apps.creators.tests.test_profiles import url
from apps.identity.models import User

pytestmark = pytest.mark.django_db


def run(*args: str) -> str:
    out = StringIO()
    call_command("vg_examples", *args, stdout=out)
    return out.getvalue()


def test_examples_cover_every_case_and_go_away(settings: object) -> None:
    assert "9" in run()
    live = services.public()
    assert set(live.values_list("format", flat=True)) == {"software", "file", "game", "book"}
    assert set(live.values_list("creator__classification", flat=True)) == {
        "solo",
        "indie_team",
        "startup",
        "oss_community",
        "established",
        "pending",  # the community page
    }
    assert live.filter(publication_mode="community").count() == 1
    badges = [services.has_badge(p) for p in live]
    assert any(badges)
    assert not all(badges)
    assert live.filter(price_model="paid").exclude(links__role="sales").count() == 0
    assert Product.objects.filter(status=Product.Status.IN_REVIEW).count() == 1
    top = explore.featured()
    assert top is not None
    assert top.featured_at is not None
    assert services.picked().count() == 4
    html = html_of(Client().get(url("catalog:explore")))
    assert "Discoveries of the week" in html
    assert "Launches" in html
    assert "já existem" in run()  # only once
    assert "removidos" in run("--remove")
    assert not Product.objects.exists()
    assert not User.objects.filter(email__endswith="@exemplos.invalid").exists()
    settings.ENV = "prod"  # type: ignore[attr-defined]
    with pytest.raises(Exception, match="local database"):
        run()
