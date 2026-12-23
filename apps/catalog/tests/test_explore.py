"""E-F4.5 part 1: Explore, search on the same screen, filters, order, highlight (D-047, D-051, D-088)."""

# ruff: noqa: F811 - pytest fixtures imported from test_publish

from __future__ import annotations

from typing import Any

import pytest
from django.test import Client

from apps.catalog import explore
from apps.catalog.models import Need, Product
from apps.catalog.tests.test_publish import ana, html_of, live, moderator  # noqa: F401 - fixtures
from apps.creators.models import CreatorProfile
from apps.creators.tests.test_profiles import account, client_for, named, url
from apps.identity.models import User

pytestmark = pytest.mark.django_db


def page(**params: Any) -> str:
    response = Client().get(url("catalog:explore"), params)
    assert response.status_code == 200
    return html_of(response)


def names(**params: Any) -> list[str]:
    return [card["name"] for card in explore.results(explore.parse(params)).cards]


@pytest.fixture
def shelf(ana: User, moderator: User) -> dict[str, Product]:
    return {
        "gastos": live(ana, moderator, "https://gastos.example/"),
        "jogo": live(
            ana,
            moderator,
            "https://jogo.example/",
            name="Labirinto Noturno",
            format="game",
            tagline="Um jogo de quebra-cabeça para o navegador",
            tri={"runs_in_browser": "yes"},
        ),
        "livro": live(
            ana,
            moderator,
            "https://livro.example/",
            name="Guia do Crédito Consciente",
            format="book",
            tagline="Como sair das dívidas",
            price_model="paid",
        ),
    }


def test_empty_catalog_invites_to_publish() -> None:
    html = page()
    assert "No creations here yet" in html
    assert url("catalog:start") in html


def test_root_of_each_language_is_explore(client: Client) -> None:
    assert client.get("/", headers={"accept-language": "pt-BR"})["Location"] == "/pt-br/"
    assert 'aria-current="page"' in html_of(client.get("/pt-br/"))


def test_catalog_lists_and_filters(shelf: dict[str, Product]) -> None:
    assert set(names()) == {"Controle de Gastos", "Labirinto Noturno", "Guia do Crédito Consciente"}
    assert names(format="game") == ["Labirinto Noturno"]
    assert names(browser="1") == ["Labirinto Noturno"]
    assert names(price="paid") == ["Guia do Crédito Consciente"]
    assert names(need="money", format="file") == ["Controle de Gastos"]
    assert names(format="nonsense") == names()  # unknown values are ignored
    html = page(format="game")
    assert 'class="vg-chip is-on" href="/en/?format=game" aria-current="true"' in html


def test_search_ignores_accents_case_and_small_typos(shelf: dict[str, Product]) -> None:
    assert names(q="credito") == ["Guia do Crédito Consciente"]
    assert names(q="CONTRLE") == ["Controle de Gastos"]  # typo in the name
    assert names(q="dívidas") == ["Guia do Crédito Consciente"]  # in the one-line text
    assert names(q="ana lima") != []  # creator name
    assert names(q="labirinto inexistente") == []  # every word must match
    html = page(q="credito")
    assert "Results for “credito”" in html
    assert "Highlight" not in html  # no highlight while searching


def test_order_by_relevance_puts_the_name_first(ana: User, moderator: User) -> None:
    live(ana, moderator, "https://a.example/", name="Planilha de Metas", tagline="Para quem gosta de gastos")
    live(ana, moderator, "https://b.example/", name="Gastos da Casa")
    assert names(q="gastos")[0] == "Gastos da Casa"
    assert names(q="gastos", sort="recent")[0] == "Gastos da Casa"  # the newest
    assert explore.parse({"sort": "relevance"}).sorting == "recent"  # relevance needs words


def test_highlight_chosen_by_the_team_or_the_latest_independent(
    shelf: dict[str, Product], ana: User, moderator: User
) -> None:
    CreatorProfile.objects.filter(products=shelf["gastos"]).update(classification="established")
    assert explore.featured() is None  # nobody independent
    CreatorProfile.objects.filter(products=shelf["gastos"]).update(classification="solo")
    assert explore.featured() == Product.objects.get(name="Guia do Crédito Consciente")
    team = account("cur@example.test", "curator")
    client_for(team).post(url("catalog:featured"), {"id": shelf["jogo"].pk, "on": "1"})
    assert explore.featured() == shelf["jogo"]
    html = page()
    assert "Highlight" in html
    link = url("catalog:product", shelf["jogo"].slug)
    assert html.count(f'href="{link}"') == 1  # not repeated in the grid
    client_for(team).post(url("catalog:featured"), {"id": shelf["jogo"].pk, "on": "0"})
    assert explore.featured() != shelf["jogo"]
    assert client_for(ana).get(url("catalog:featured")).status_code == 403


def test_phrases_get_a_guided_answer(shelf: dict[str, Product]) -> None:
    guided = explore.guided("quero organizar minhas contas")
    assert guided[0]["key"] == "money"
    assert len(guided) <= 3
    assert explore.guided("gastos") == []  # one word is a normal search
    html = page(q="quero organizar minhas contas")
    assert "Maybe you are looking for" in html
    assert "/en/?need=money" in html


def test_team_edits_the_words_people_use(moderator: User) -> None:
    team = account("cur@example.test", "curator")
    need = Need.objects.get(key="health")
    data = {f"name_{c}": need.names[c] for c in need.names} | {
        "words_pt-br": "corrida, corrida, yoga",
        "active": "yes",
    }
    client_for(team).post(url("catalog:categories") + f"?id={need.pk}", data)
    need.refresh_from_db()
    assert need.synonyms["pt-br"] == ["corrida", "yoga"]


def test_people_tab(shelf: dict[str, Product]) -> None:
    other = account("bia@example.test")
    named(other, "Bia Souza", "biasouza")
    html = page(q="souza", tab="people")
    assert "Bia Souza" in html
    assert "Ana Lima" not in html
    assert "People <span" in page(q="souza")


def test_pages(shelf: dict[str, Product], monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(explore, "PER_PAGE", 2)
    first = explore.results(explore.parse({}))
    assert (len(first.cards), first.total, first.more) == (2, 3, True)
    assert len(explore.results(explore.parse({"page": "2"})).cards) == 1
    assert "?independent=1&amp;page=2" in page(independent="1")  # filtered: no highlight


def test_header_search_and_language_menu_lead_here() -> None:
    html = page()
    assert f'action="{url("catalog:explore")}"' in html
    assert 'hreflang="pt-BR"' in html
    assert 'class="vg-lang"' in html


def test_explore_is_public_and_cacheable(shelf: dict[str, Product]) -> None:
    response = Client().get(url("catalog:explore"), {"q": "gastos"})
    assert "public" in response["Cache-Control"]
