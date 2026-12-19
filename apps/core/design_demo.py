"""Fictional sample data for the design system showcase (/<lang>/design/) only.

Never stored in the database (D-063); the page is closed in production except for the team.
Texts are fixed pt-BR on purpose: this is a reference page, not product copy.
"""

from __future__ import annotations

from typing import Any

ITEMS: dict[str, dict[str, Any]] = {
    "caixa": {
        "name": "Caixa Clara",
        "tagline": "Planilha que organiza as contas da casa em 10 minutos por mês.",
        "format": "file",
        "author": "Marina Duarte",
        "price": "R$ 19",
        "heat": {"value": 93, "level": "boiling"},
    },
    "pomar": {
        "name": "Pomar",
        "tagline": "Lista de compras que aprende o que acaba primeiro.",
        "format": "software",
        "author": "Rafael Costa",
        "price": "Grátis",
        "heat": {"value": 72, "level": "hot"},
    },
    "viagem": {
        "name": "Roteiro de Viagem",
        "tagline": "Planeje dias, custos e reservas num lugar só.",
        "format": "file",
        "author": "Júlia Prado",
        "price": "R$ 9",
    },
    "python": {
        "name": "Python para Quem Tem Pressa",
        "tagline": "O básico de programação em fins de semana.",
        "format": "book",
        "author": "Leo Martins",
        "price": "R$ 29",
        "heat": {"value": 58, "level": "warm"},
    },
    "labirinto": {
        "name": "Labirinto 8-bit",
        "tagline": "Um labirinto por dia, com placar entre amigos.",
        "format": "game",
        "author": "Estúdio Pixel Raso",
        "price": "Grátis",
    },
    "fotos": {
        "name": "Fotos em Ordem",
        "tagline": "Renomeia e separa fotos antigas por data e lugar.",
        "format": "software",
        "author": "Tiago Mendes",
        "price": "R$ 15",
        "sponsored": True,
    },
}
for key, item in ITEMS.items():
    item["url"] = f"#{key}"


def demo() -> dict[str, Any]:
    i = ITEMS
    return {
        "cards": [i["pomar"], i["viagem"], i["python"], i["fotos"]],
        "shelf": [i["caixa"], i["pomar"], i["labirinto"], i["python"], i["viagem"], i["fotos"]],
        "feature": i["caixa"],
        "covers": [
            {"name": "Planner de Estudos", "format": "file"},
            {"name": "Contas em Dia", "format": "software"},
            {"name": "Labirinto 8-bit", "format": "game"},
            {"name": "Guia do Primeiro Emprego", "format": "book"},
        ],
        "collections": [
            {
                "url": "#c1",
                "name": "Casa em ordem",
                "team": True,
                "count": 12,
                "followers": 340,
                "items": [i["caixa"], i["pomar"], i["viagem"]],
            },
            {
                "url": "#c2",
                "name": "Aprender no fim de semana",
                "by": "Ana Lima",
                "count": 1,
                "followers": 1,
                "items": [i["python"]],
            },
        ],
        "playlist": [
            (1, i["caixa"], "Abre pronta e já organiza o mês."),
            (2, i["pomar"], "O cardápio vira lista de mercado."),
        ],
        "post": {
            "who": "Bruno Reis",
            "collection": "Casa em ordem",
            "quote": "Uso todo mês para fechar as contas da casa.",
            "item": i["caixa"],
            "likes": 34,
        },
        "creators": [
            {
                "url": "#cr1",
                "name": "Marina Duarte",
                "classification": "solo",
                "summary": "Planilhas simples para finanças da casa.",
                "works": [i["caixa"], i["viagem"], i["pomar"]],
            },
            {
                "url": "#cr2",
                "name": "Estúdio Pixel Raso",
                "classification": "indie_team",
                "summary": "Jogos curtos para jogar no intervalo.",
                "works": [i["labirinto"], i["pomar"]],
            },
            {
                "url": "#cr3",
                "name": "Leo Martins",
                "classification": "pending",
                "summary": "Livros práticos de programação.",
                "works": [i["python"]],
            },
        ],
        "trust": {
            "published_by": {"value": "Marina Duarte, a criadora", "note": "Vínculo comprovado"},
            "leads_to": {"value": "Loja da criadora", "note": "Site externo"},
            "price": {"value": "R$ 19", "note": "Pagamento único"},
            "works_on": {"value": "Excel e Google Sheets"},
            "macros": {"value": "Não", "note": "Abre sem permissões especiais"},
        },
        "stats": [
            {"label": "Temperatura", "value": "78 · Quente", "note": "em alta", "heat": True},
            {"label": "Avaliação", "value": "4,7 ★", "note": "92 avaliações"},
            {"label": "Favoritos", "value": "1,2 mil", "note": "salvaram"},
            {"label": "Preço", "value": "R$ 19", "note": "pagamento único"},
            {"label": "Versão", "value": "2.1", "note": "há 5 dias"},
        ],
        "events": [
            {"icon": "check", "title": "Pedido enviado", "when": "10/12 · 14:02"},
            {
                "icon": "clock",
                "title": "Verificação automática",
                "detail": "em andamento",
                "when": "prazo estimado: até 2 dias",
            },
            {"icon": "heart", "title": "Você favoritou Pomar", "when": "ontem", "private": True},
        ],
        "queue": {
            "url": "#q1",
            "kind": "Publicação",
            "title": "Planner de Estudos",
            "sender": "@voce",
            "age": "há 3 h",
            "checks": [
                {"label": "URL", "ok": True},
                {"label": "HTTPS", "ok": True},
                {"label": "Duplicidade", "ok": False},
            ],
            "priority": "medium",
        },
    }
