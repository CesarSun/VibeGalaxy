"""Domain components (E-F3.4 part 2): catalogue rules that must not regress."""

from __future__ import annotations

import re

from django.template import Context, Template
from django.utils import translation

from apps.core.covers import PALETTE, cover_svg, name_hash


def render(source: str, **context: object) -> str:
    with translation.override("en"):
        return Template("{% load ui %}" + source).render(Context(context))


def test_cover_is_deterministic_and_depends_on_name() -> None:
    assert cover_svg("Caixa Clara", "file") == cover_svg("Caixa Clara", "file")
    assert cover_svg("Caixa Clara", "file") != cover_svg("Caixa Escura", "file")


def test_cover_hash_matches_the_javascript_prototype() -> None:
    # (h*31 + code) >>> 0 over UTF-16 units, as genCover in E-F2.5-design-system.html
    assert name_hash("a") == 97
    assert name_hash("ab") == 97 * 31 + 98
    assert name_hash("ç") == 0xE7
    assert name_hash("😀") == (0xD83D * 31 + 0xDE00) & 0xFFFFFFFF


def test_cover_escapes_the_name_and_never_has_script_or_style() -> None:
    svg = str(cover_svg('<script>alert("x")</script> & co', "software"))
    assert "<script" not in svg
    assert "&lt;script&gt;" in svg
    assert "style=" not in svg
    assert 'aria-hidden="true"' in svg


def test_cover_unknown_format_falls_back_and_long_names_are_cut() -> None:
    assert cover_svg("X", "spaceship") == cover_svg("X", "software")
    svg = str(cover_svg("Um nome muito comprido para caber na capa gerada", "book"))
    assert "Um nome muito comprido para…" in svg


def test_cover_uses_only_the_approved_palette() -> None:
    allowed = {dark for dark, _ in PALETTE} | {light for _, light in PALETTE}
    svg = str(cover_svg("Pomar", "game"))
    stop = re.search(r'<stop offset="0" stop-color="(#[0-9A-F]{6})"', svg)
    assert stop
    assert stop.group(1) in allowed


def test_plain_cover_has_no_name() -> None:
    assert "<text" not in str(cover_svg("Pomar", "file", with_name=False))
    assert "Pomar" in str(cover_svg("Pomar", "file"))


def test_cover_tag_prefers_the_authorised_image() -> None:
    html = render(
        "{% cover item %}", item={"name": "Pomar", "format": "software", "cover_url": "/media/p.png"}
    )
    assert '<img src="/media/p.png" alt=""' in html
    assert "<svg" not in html


def test_heat_is_hidden_without_data() -> None:
    assert render("{% heat data %}", data=None).strip() == ""
    assert "72 · Hot" in render("{% heat data %}", data={"value": 72, "level": "hot"})


def test_product_card_shows_name_format_price_and_sponsored_label() -> None:
    item = {
        "url": "/x/",
        "name": "Pomar",
        "tagline": "Lista",
        "format": "software",
        "author": "Rafa",
        "price": "Free",
        "sponsored": True,
    }
    html = render("{% product_card item %}", item=item)
    assert 'href="/x/"' in html
    assert "Pomar" in html
    assert "App · Rafa" in html
    assert "Free" in html
    assert "Sponsored" in html  # text label, not colour only
    assert html.count("<a ") == 1  # one clickable area


def test_trust_sheet_always_has_six_fields_in_order() -> None:
    html = render("{% trust_sheet trust %}", trust={"price": {"value": "$5", "note": "once"}, "macros": "No"})
    labels = re.findall(r"<small>(.*?)</small>", html)
    assert labels == [
        "Who published",
        "Leads to",
        "Price",
        "Works on",
        "Contains macros or scripts",
        "Last update",
    ]
    assert html.count("Not provided") == 4
    assert "$5" in html
    assert "No" in html


def test_item_stats_never_shows_more_than_five() -> None:
    stats = [{"label": f"S{n}", "value": n} for n in range(7)]
    assert render("{% item_stats stats %}", stats=stats).count("<dt>") == 5


def test_mosaic_adapts_to_number_of_works() -> None:
    works = [{"name": f"W{n}", "format": "game"} for n in range(5)]
    html = render(
        "{% creator_card cr %}", cr={"url": "#", "name": "Ana", "classification": "solo", "works": works}
    )
    assert "vg-mosaic--3" in html
    assert "Solo creator" in html
    one = render(
        "{% collection_card c %}",
        c={"url": "#", "name": "C", "team": True, "count": 1, "followers": 2, "items": works[:1]},
    )
    assert "vg-mosaic--1" in one
    assert "By the team" in one
    assert "1 item" in one
    assert "2 followers" in one


def test_official_page_claims_a_proven_link_only_with_the_badge() -> None:
    assert "link proven" not in render("{% modality True %}")
    assert "link proven" in render("{% modality True verified=True %}")
