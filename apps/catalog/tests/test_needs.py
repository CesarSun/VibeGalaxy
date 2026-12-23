"""D-082: what a creation helps with, genre of games, "other" and the team's list."""

from __future__ import annotations

from typing import Any

import pytest
from django.conf import settings
from django.test import Client
from django.utils import translation

from apps.audit.models import AuditLog
from apps.catalog import needs, requests, services
from apps.catalog.models import Need, Product
from apps.catalog.tests.test_publish import (  # noqa: F401 - fixtures
    ana,
    changes,
    html_of,
    live,
    moderator,
    ready,
    refusal,
    web,
)
from apps.creators.tests.test_profiles import account as make_account
from apps.identity.models import User

pytestmark = pytest.mark.django_db
URL = "/pt-br/manage/categories/"


def pk(key: str) -> str:
    return str(Need.objects.get(key=key).pk)


def names(**over: str) -> dict[str, str]:
    return {"en": "Travel", "pt-br": "Viajar", "es": "Viajar"} | over


def save(product: Product, actor: User, **over: Any) -> Product:
    return services.save_draft(product, changes(product, **over), actor=actor)


# --- Choosing ----------------------------------------------------------


def test_first_list_is_complete_in_every_language() -> None:
    assert Need.objects.filter(kind="need").count() == 12
    assert Need.objects.filter(kind="genre").count() == 7
    codes = {code for code, _name in settings.PUBLIC_LANGUAGES}
    for need in Need.objects.all():
        assert set(need.names) == codes, need.key
        assert all(need.names.values()), need.key
    with translation.override("pt-br"):
        assert needs.label(Need.objects.get(key="money")) == "Cuidar do dinheiro"


def test_answer_is_required_to_send_but_not_to_save(ana: User) -> None:  # noqa: F811
    product = ready(ana, needs=())
    assert {task.key for task in services.checklist(product) if not task.done} == {"needs"}
    assert refusal(lambda: services.submit(product, actor=ana)) == "incomplete"
    product = save(product, ana, needs=("", pk("business"), pk("money")))
    assert [need.key for need in needs.chosen(product)] == ["business", "money"]  # the first is the main
    assert services.submit(product, actor=ana).status == "in_review"


@pytest.mark.parametrize(
    ("values", "other", "code"),
    [
        (("999999",), "", "invalid"),
        (("nada",), "", "invalid"),
        (("other",), "  ", "required"),
        (("other",), "x" * 61, "too_long"),
    ],
)
def test_bad_answers_are_refused(ana: User, values: tuple[str, ...], other: str, code: str) -> None:  # noqa: F811
    product = ready(ana)
    assert refusal(lambda: save(product, ana, needs=values, need_other=other)) == code


def test_limit_repetition_and_other(ana: User) -> None:  # noqa: F811
    product = ready(ana)
    four = tuple(pk(key) for key in ("money", "routine", "business", "fun"))
    assert refusal(lambda: save(product, ana, needs=four)) == "invalid"
    product = save(product, ana, needs=(pk("fun"), pk("fun")))
    assert len(needs.chosen(product)) == 1
    product = save(product, ana, needs=("other", pk("home")), need_other=" Cuidar  de plantas ")
    assert product.need_other == "Cuidar de plantas"
    with translation.override("pt-br"):
        assert needs.names_of(product) == "Cuidar de plantas, Casa e família"
    assert save(product, ana, needs=(pk("home"),), need_other="sobra").need_other == ""


def test_games_answer_with_a_genre(ana: User) -> None:  # noqa: F811
    product = ready(ana)
    assert refusal(lambda: save(product, ana, format="game", needs=(pk("money"),))) == "invalid"
    assert refusal(lambda: save(product, ana, needs=(pk("puzzle"),))) == "invalid"
    assert needs.names_of(save(product, ana, format="game", needs=(pk("puzzle"),)))


def test_form_uses_the_group_of_the_format(ana: User) -> None:  # noqa: F811
    product = ready(ana)
    client = Client()
    client.force_login(ana)
    url = f"/pt-br/accounts/creations/{product.pk}/draft/"
    shown = html_of(client.get(url))
    assert "Ajuda a fazer o quê?" in shown
    assert "Qual é o gênero?" in shown
    data = {
        "link": product.official_url,
        "name": "Jogo",
        "format": "game",
        "needs": [pk("money"), "", ""],
        "genres": [pk("puzzle"), "", ""],
    }
    assert client.post(url, data).status_code == 302
    assert [need.key for need in needs.chosen(product)] == ["puzzle"]
    wrong = html_of(client.post(url, data | {"genres": ["other", "", ""]}))
    assert 'id="h-genres-other"' in wrong
    assert "Preencha este campo." in wrong


def test_public_page_and_correction_by_the_team(ana: User, moderator: User, client: Client) -> None:  # noqa: F811
    product = live(ana, moderator)
    assert "Cuidar do dinheiro" in html_of(client.get(f"/pt-br/products/{product.slug}/"))
    text = services.original(product)
    base = (product.name, text.tagline, text.description, product.price_model, product.official_url)
    assert requests.fix(product, requests.Fix(*base), actor=moderator) == []
    changed = requests.fix(product, requests.Fix(*base, needs=(pk("business"),)), actor=moderator)
    assert changed == ["needs"]
    empty = requests.Fix(*base, needs=("", "", ""))
    assert refusal(lambda: requests.fix(product, empty, actor=moderator)) == "required"
    assert "Tocar um negócio" in html_of(client.get(f"/pt-br/products/{product.slug}/"))


# --- The team's list -----------------------------------------------------


def test_switched_off_item_stays_only_where_it_was(ana: User) -> None:  # noqa: F811
    product = ready(ana)
    money = Need.objects.get(key="money")
    needs.save(money, names=money.names, hints=money.hints, is_active=False, actor_id=ana.pk)
    save(product, ana, needs=(str(money.pk),))  # it already had it
    other = services.start(ana, "https://outra.example/", mine=True)[0]
    assert refusal(lambda: save(other, ana, needs=(str(money.pk),))) == "invalid"


def test_team_adds_changes_and_orders(client: Client) -> None:
    curator = make_account("cura@example.test", "curator")
    client.force_login(curator)
    data = {f"name_{code}": name for code, name in names().items()}
    assert client.post(f"{URL}?new=need", data | {"active": "yes"}).status_code == 302
    need = Need.objects.get(key="travel")
    assert (need.kind, need.position, need.is_active) == ("need", 12, True)
    missing = client.post(f"{URL}?id={need.pk}", data | {"name_es": " "})
    assert missing.status_code == 422
    assert "Preencha este campo." in html_of(missing)
    client.post(f"{URL}{need.pk}/move/", {"to": "up"})
    assert list(Need.objects.filter(kind="need").values_list("key", flat=True))[-2:] == ["travel", "fun"]
    client.post(f"{URL}{pk('money')}/move/", {"to": "up"})  # already the first: nothing happens
    assert needs.options("need")[0].key == "money"
    actions = set(AuditLog.objects.filter(action__startswith="need.").values_list("action", flat=True))
    assert actions == {"need.created", "need.moved"}


def test_same_name_gets_its_own_key(ana: User) -> None:  # noqa: F811
    first, second = (
        needs.save(None, names=names(), hints={}, is_active=True, actor_id=ana.pk) for _n in range(2)
    )
    assert (first.key, second.key) == ("travel", "travel-2")


def test_only_who_curates_opens_the_list(ana: User, moderator: User, client: Client) -> None:  # noqa: F811
    assert client.get(URL).status_code == 302
    for user in (ana, moderator):
        client.force_login(user)
        assert client.get(URL).status_code == 403
        assert client.post(f"{URL}{pk('money')}/move/", {"to": "down"}).status_code == 403


def test_team_reads_what_people_wrote_in_other(ana: User, client: Client) -> None:  # noqa: F811
    ready(ana, address="https://rascunho.example/", needs=("other",), need_other="Rascunho secreto")
    product = ready(ana, needs=("other",), need_other="Cuidar de plantas")
    services.submit(product, actor=ana)
    client.force_login(make_account("cura@example.test", "curator"))
    shown = html_of(client.get(URL))
    assert "Cuidar de plantas" in shown
    assert "Rascunho secreto" not in shown  # drafts are private
