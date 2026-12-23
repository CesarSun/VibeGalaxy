"""E-F3.2: language-prefixed URLs, hreflang, translations, plurals and pseudo-locale."""

from __future__ import annotations

import pytest
from django.test import Client

pytestmark = pytest.mark.django_db  # the entrance (Explore) reads the catalog


@pytest.mark.parametrize(
    ("accept_language", "location"),
    [("pt-BR,pt;q=0.9", "/pt-br/"), ("es-AR", "/es/"), ("en-US", "/en/"), ("de-DE", "/en/"), ("", "/en/")],
)
def test_root_redirects_to_language_prefix(client: Client, accept_language: str, location: str) -> None:
    response = client.get("/", headers={"accept-language": accept_language})
    assert response.status_code == 302
    assert response["Location"] == location
    assert "no-store" in response["Cache-Control"]


def test_root_never_redirects_to_pseudo_locale(client: Client) -> None:
    response = client.get("/", headers={"accept-language": "en-XA"})
    assert response["Location"] == "/en/"


@pytest.mark.parametrize(
    ("prefix", "html_lang", "heading", "empty"),
    [
        ("/en/", "en", "Explore", "No creations here yet"),
        ("/pt-br/", "pt-BR", "Explorar", "Ainda não há criações por aqui"),
        ("/es/", "es", "Explorar", "Todavía no hay creaciones aquí"),
    ],
)
def test_entrance_in_each_language(
    client: Client, prefix: str, html_lang: str, heading: str, empty: str
) -> None:
    response = client.get(prefix)
    html = response.content.decode()
    assert response.status_code == 200
    assert f'<html lang="{html_lang}"' in html
    assert f'<h1 class="m-0">{heading}</h1>' in html
    assert empty in html
    assert f'<link rel="canonical" href="http://testserver{prefix}">' in html


def test_hreflang_is_reciprocal_with_x_default(client: Client) -> None:
    for prefix in ("/en/", "/pt-br/", "/es/"):
        html = client.get(prefix).content.decode()
        assert '<link rel="alternate" hreflang="en" href="http://testserver/en/">' in html
        assert '<link rel="alternate" hreflang="pt-BR" href="http://testserver/pt-br/">' in html
        assert '<link rel="alternate" hreflang="es" href="http://testserver/es/">' in html
        assert '<link rel="alternate" hreflang="x-default" href="http://testserver/en/">' in html
        assert "en-XA" not in html
        assert "/en-xa/" not in html


def test_beta_pages_are_not_indexed(client: Client) -> None:
    assert '<meta name="robots" content="noindex, nofollow">' in client.get("/en/").content.decode()


def test_pseudo_locale_expands_text_and_keeps_placeholders(client: Client) -> None:
    html = client.get("/en-xa/?q=nada").content.decode()
    heading = html.split('<h1 class="m-0">', 1)[1].split("</h1>", 1)[0]
    assert heading.startswith("[")  # expanded pseudo text
    assert "“nada”" in heading  # the placeholder was filled, not translated
    assert "%(q)s" not in html


def test_unknown_language_prefix_is_404(client: Client) -> None:
    assert client.get("/de/").status_code == 404
