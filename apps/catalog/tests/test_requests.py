"""E-F4.2 part 2: corrections and removals (RF-PUB-05, D-081 item 4)."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

import pytest
from django.core.cache import cache
from django.test import Client
from django.utils import timezone

from apps.audit.models import AuditLog
from apps.catalog import needs, requests, services
from apps.catalog.models import Product
from apps.catalog.tests.test_publish import (  # noqa: F401 - fixtures
    ana,
    changes,
    html_of,
    live,
    moderator,
    refusal,
    web,
)
from apps.creators.tests.test_profiles import account as make_account
from apps.creators.tests.test_profiles import named
from apps.identity.models import User
from apps.identity.services import account_deleting, account_exporting
from apps.moderation import services as moderation
from apps.moderation.models import ModerationCase, Report
from apps.notifications.models import EmailOutbox
from apps.notifications.services import render

pytestmark = pytest.mark.django_db
TEXT = "O preço mudou, agora é gratuito."
GUEST = "autora@example.test"


@pytest.fixture(autouse=True)
def _fresh_limits() -> None:
    cache.clear()


@pytest.fixture
def page(ana: User, moderator: User) -> Product:  # noqa: F811
    return live(ana, moderator)


def community(judge: User, address: str = "https://gastos.example/") -> Product:
    """Suggested by someone else, approved by another person of the team."""
    author = make_account("fa@example.test", "curator")
    author.ui_language = "pt-br"
    author.save()
    product, _ = services.start(author, address, mine=False)
    product = services.save_draft(product, changes(product, credit="Bia Lima"), actor=author)
    product = services.submit(product, actor=author)
    case = moderation.queue().get(target_id=product.pk)
    moderation.decide(case, "approve", "meets_rules", actor_id=judge.pk)
    product.refresh_from_db()
    EmailOutbox.objects.all().delete()
    return product


def ask(product: Product, topic: str = "wrong", **over: Any) -> Report:
    data: dict[str, Any] = {"email": GUEST, "ip": "203.0.113.9", "language": "pt-br"}
    return requests.send(product, topic, TEXT, **(data | over))


def judge_it(report: Report, judge: User, decision: str, note: str = "Porque sim") -> ModerationCase:
    case = moderation.queue().get(pk=report.case_id)
    reason = moderation.present(case).approve_reason if decision == "approve" else "meets_rules"
    return moderation.decide(case, decision, reason, actor_id=judge.pk, note=note)


def state(report: Report) -> str:
    return requests.answer(Report.objects.select_related("case").get(pk=report.pk)).state


def sent(template: str) -> list[EmailOutbox]:
    return list(EmailOutbox.objects.filter(template=f"catalog/{template}").order_by("pk"))


# --- Asking -----------------------------------------------------------


def test_anyone_asks_without_an_account_and_follows_the_answer(
    moderator: User,  # noqa: F811
    client: Client,
) -> None:
    product = community(moderator)
    shown = html_of(client.get(f"/pt-br/products/{product.slug}/"))
    form_url = f"/pt-br/products/{product.slug}/request/"
    assert f"{form_url}?about=fix" in shown
    assert f"{form_url}?about=remove" in shown
    form = client.get(f"{form_url}?about=remove")
    assert "no-store" in form["Cache-Control"]
    assert 'value="creator" checked' in html_of(form)
    assert "Seu e-mail para a resposta" in html_of(form)
    sent_form = client.post(form_url, {"topic": "wrong", "text": TEXT, "email": GUEST})
    assert sent_form.status_code == 302
    followed = client.get(sent_form["Location"])
    assert "Pedido recebido" in html_of(followed)
    assert followed["Referrer-Policy"] == "no-referrer"
    report = Report.objects.get()
    assert (report.contact_email, report.reporter_id, report.payload["language"]) == (GUEST, None, "pt-br")
    assert report.case.due_at is not None
    assert client.get(sent_form["Location"][:-3] + "xx/").status_code == 404


def test_official_page_has_a_discreet_way_to_ask(page: Product, client: Client) -> None:
    shown = client.get(f"/pt-br/products/{page.slug}/")
    assert f"/pt-br/products/{page.slug}/request/" in html_of(shown)
    assert "public" in shown["Cache-Control"]


def test_signed_in_person_is_not_asked_for_an_email(page: Product, client: Client) -> None:
    bia = make_account("bia@example.test")
    client.force_login(bia)
    url = f"/pt-br/products/{page.slug}/request/"
    assert 'id="f-email"' not in html_of(client.get(url))
    client.post(url, {"topic": "other", "text": TEXT, "email": GUEST})
    report = Report.objects.get()
    assert (report.reporter_id, report.contact_email) == (bia.pk, "")


@pytest.mark.parametrize(
    ("over", "code"),
    [
        ({"email": ""}, "required"),
        ({"email": "sem-arroba"}, "invalid_email"),
        ({"evidence": "javascript:alert(1)"}, "invalid_link"),
        ({"evidence": "http://127.0.0.1/"}, "invalid_link"),
        ({"topic": "nope"}, "invalid"),
        ({"text": "curto"}, "note_short"),
        ({"text": "x" * 2001}, "too_long"),
    ],
)
def test_bad_requests_are_explained(page: Product, over: dict[str, str], code: str) -> None:
    data: dict[str, Any] = {"topic": "wrong", "text": TEXT, "email": GUEST, "evidence": ""} | over
    topic, text = data.pop("topic"), data.pop("text")
    assert refusal(lambda: requests.send(page, topic, text, ip="203.0.113.9", **data)) == code
    assert not Report.objects.exists()


def test_error_keeps_what_was_typed(page: Product, client: Client) -> None:
    url = f"/pt-br/products/{page.slug}/request/"
    response = client.post(url, {"topic": "wrong", "text": TEXT, "email": "x"})
    assert response.status_code == 422
    assert TEXT in html_of(response)
    assert "Digite um e-mail válido." in html_of(response)


def test_robots_repetition_and_floods_stop(page: Product, client: Client) -> None:
    url = f"/pt-br/products/{page.slug}/request/"
    data = {"topic": "wrong", "text": TEXT, "email": GUEST}
    assert client.post(url, data | {"website": "https://spam.example"}).status_code == 422
    assert not Report.objects.exists()
    ask(page)
    assert refusal(lambda: ask(page, email=GUEST.upper())) == "already_asked"
    for n in range(3):
        ask(page, email=f"p{n}@example.test")
    assert refusal(lambda: ask(page, email="mais@example.test")) == "too_many_requests"
    assert ask(page, email="outra@example.test", ip="198.51.100.7").case.reports.count() == 5


def test_urgent_requests_go_first(page: Product) -> None:
    ask(page, "wrong")
    removal = ask(page, "creator")
    assert moderation.queue().first() == removal.case
    assert ask(page, "link", email="b@example.test").case.priority == ModerationCase.Priority.SECURITY


# --- Correcting -------------------------------------------------------


def test_team_corrects_the_page_and_everyone_is_told(moderator: User, client: Client) -> None:  # noqa: F811
    product = community(moderator)
    report = ask(product, evidence="https://gastos.example/precos")
    client.force_login(moderator)
    queue = html_of(client.get(f"/pt-br/manage/moderation/?id={report.case_id}"))
    fix_url = f"/pt-br/manage/creations/{product.pk}/fix/"
    for piece in ("Informação errada", GUEST, "https://gastos.example/precos", TEXT, fix_url):
        assert piece in queue
    text = services.original(product)
    data = {
        "name": "Controle de Gastos 2",
        "tagline": text.tagline,
        "description": text.description,
        "price_model": "paid",
        "link": "https://gastos.example/novo",
        "needs": list(needs.answers(product)),
    }
    response = client.post(f"{fix_url}?case={report.case_id}", data)
    assert response["Location"].endswith(f"/manage/moderation/?id={report.case_id}")
    product = Product.objects.get(pk=product.pk)
    assert (product.name, product.price_model) == ("Controle de Gastos 2", "paid")
    assert product.official_url == "https://gastos.example/novo"
    assert product.links.get(role="primary").url == "https://gastos.example/novo"
    assert AuditLog.objects.get(action="product.fixed").data == {"changed": ["name", "price_model", "link"]}
    assert "corrigiu" in render(sent("corrected")[0]).body
    client.post(
        f"/pt-br/manage/moderation/{report.case_id}/decide/", {"decision": "approve", "note": "Obrigada!"}
    )
    assert state(report) == "accepted"
    message = render(sent("request_answer")[0])
    assert message.to == [GUEST]
    assert "conferida e corrigida" in message.body
    assert "Obrigada!" in message.body


def test_only_the_team_corrects_and_official_links_stay(page: Product, client: Client) -> None:
    url = f"/pt-br/manage/creations/{page.pk}/fix/"
    assert client.get(url).status_code == 302
    client.force_login(make_account("bia@example.test"))
    assert client.get(url).status_code == 403
    mod = User.objects.get(email="mod@example.test")
    before = page.official_url
    text = services.original(page)
    fix = requests.Fix("Outro nome", text.tagline, text.description, "free", "https://golpe.example/")
    assert requests.fix(page, fix, actor=mod) == ["name"]
    page.refresh_from_db()
    assert (page.official_url, page.proof_status) == (before, "verified")


def test_correction_never_steals_another_link(moderator: User, ana: User) -> None:  # noqa: F811
    live(ana, moderator, "https://outra.example/")
    product = community(moderator)
    text = services.original(product)
    fix = requests.Fix(product.name, text.tagline, text.description, "free", "https://outra.example/")
    assert refusal(lambda: requests.fix(product, fix, actor=moderator)) == "duplicate"


# --- Removing ---------------------------------------------------------


def test_removal_takes_the_page_down_and_it_cannot_be_suggested_again(
    moderator: User,  # noqa: F811
    client: Client,
) -> None:
    product = community(moderator)
    report = ask(product, "creator")
    client.force_login(moderator)
    decide_url = f"/pt-br/manage/moderation/{report.case_id}/decide/"
    client.post(decide_url, {"decision": "approve"})  # without ticking the box
    assert state(report) == "waiting"
    client.post(decide_url, {"decision": "approve", "confirm": "yes"})
    assert state(report) == "accepted"
    gone = Client().get(f"/pt-br/products/{product.slug}/")
    assert gone.status_code == 410
    assert product.name not in html_of(gone)
    product.refresh_from_db()
    assert product.status == "removed"
    assert "foi retirada" in render(sent("request_answer")[0]).body
    row = sent("removed")[0]
    assert "A pedido de quem criou" in render(row).body
    row.language = "es"  # the reason follows the person's language, not the server's
    assert "A pedido de quien la creó" in render(row).body
    fan = User.objects.get(email="fa@example.test")
    assert refusal(lambda: services.start(fan, product.official_url, mine=False)) == "removed_before"
    owner = make_account("dona@example.test")
    assert services.start(owner, product.official_url, mine=True)[1]


def test_who_published_contests_the_removal_once(moderator: User, client: Client) -> None:  # noqa: F811
    product = community(moderator)
    report = ask(product, "unauthorized")
    judge_it(report, moderator, "approve")
    product.refresh_from_db()
    author = User.objects.get(email="fa@example.test")
    client.force_login(author)
    detail = f"/pt-br/accounts/creations/{product.pk}/"
    assert "Por que a página saiu do ar" in html_of(client.get(detail))
    client.post(f"{detail}contest/", {"text": "É de código aberto."})
    assert services.contest_state(product) == "contested"
    assert refusal(lambda: services.contest(product, "De novo", actor=author)) == "nothing_to_contest"
    case = moderation.queue().get()
    assert moderation.present(case).approve_reason == "meets_rules"
    moderation.decide(case, "approve", "meets_rules", actor_id=moderator.pk)
    product.refresh_from_db()
    assert product.status == "published"
    assert state(report) == "final"
    assert len(sent("published")) == 1
    assert len(sent("request_answer")) == 2


def test_kept_removal_is_final_for_who_published(moderator: User) -> None:  # noqa: F811
    product = community(moderator)
    report = ask(product, "creator")
    judge_it(report, moderator, "approve")
    product.refresh_from_db()
    author = User.objects.get(email="fa@example.test")
    services.contest(product, "Por favor", actor=author)
    moderation.decide(moderation.queue().get(), "reject", "other_rule", actor_id=moderator.pk, note="Não")
    assert services.contest_state(product) == "final"
    assert state(report) == "accepted"
    assert "é definitiva" in render(sent("removed")[-1]).body
    assert len(sent("request_answer")) == 1  # nothing changed for who asked


def test_page_never_comes_back_over_another_one(moderator: User) -> None:  # noqa: F811
    product = community(moderator)
    judge_it(ask(product, "creator"), moderator, "approve")
    product.refresh_from_db()
    services.contest(product, "Volta", actor=User.objects.get(email="fa@example.test"))
    contest = moderation.queue().get()
    owner = make_account("dona@example.test")
    named(owner)
    live(owner, moderator, product.official_url)
    with pytest.raises(moderation.ModerationRefused, match="duplicate"):
        moderation.decide(contest, "approve", "meets_rules", actor_id=moderator.pk)


def test_refused_request_can_be_contested_once(moderator: User, client: Client) -> None:  # noqa: F811
    product = community(moderator)
    report = ask(product, "creator")
    judge_it(report, moderator, "reject", "Não deu para confirmar")
    url = f"/pt-br/requests/{requests.token_of(report)}/"
    assert "Não deu para confirmar" in html_of(client.get(url))
    assert "contestar uma vez" in render(sent("request_answer")[0]).body
    client.post(url, {"text": "Aqui está a prova"})
    assert state(report) == "contested"
    client.post(url, {"text": "Outra vez"})
    contest = moderation.queue().get()
    about = moderation.present(contest)
    assert {TEXT} <= {t.value for t in about.texts}
    moderation.decide(contest, "approve", about.approve_reason, actor_id=moderator.pk)
    product.refresh_from_db()
    assert (product.status, state(report)) == ("removed", "accepted")
    assert services.contest_state(product) == "final"


def test_two_open_contests_on_the_same_page_do_not_clash(moderator: User) -> None:  # noqa: F811
    product = community(moderator)
    first, second = ask(product, "wrong"), ask(product, "creator")
    for report in (first, second):
        judge_it(report, moderator, "reject")
        requests.contest(Report.objects.get(pk=report.pk), "Discordo")
    assert moderation.queue().count() == 2


def test_nobody_decides_their_own_request(page: Product, ana: User) -> None:  # noqa: F811
    other = make_account("mod2@example.test", "moderator")
    report = requests.send(page, "wrong", TEXT, user=other)
    with pytest.raises(moderation.ModerationRefused, match="own_item"):
        judge_it(report, other, "approve")
    assert state(report) == "waiting"


def test_correction_is_answered_even_after_the_page_left(moderator: User) -> None:  # noqa: F811
    product = community(moderator)
    correction, removal = ask(product, "wrong"), ask(product, "creator")
    judge_it(removal, moderator, "approve")
    judge_it(correction, moderator, "reject")
    assert state(correction) == "refused"


# --- Privacy -----------------------------------------------------------


def test_contact_is_erased_after_ninety_days_but_not_during_a_contest(
    moderator: User,  # noqa: F811
) -> None:
    product = community(moderator)
    done, contested = ask(product, "wrong"), ask(product, "creator")
    for report in (done, contested):
        judge_it(report, moderator, "reject")
    requests.contest(Report.objects.get(pk=contested.pk), "Discordo")
    ModerationCase.objects.update(updated_at=timezone.now() - timedelta(days=91))
    assert moderation.erase_old_contacts() == 1
    done.refresh_from_db()
    contested.refresh_from_db()
    assert (done.contact_email, contested.contact_email) == ("", GUEST)


def test_account_export_and_deletion_cover_the_requests(page: Product) -> None:
    bia = make_account("bia@example.test")
    report = requests.send(page, "wrong", TEXT, user=bia)
    exported: dict[str, Any] = {}
    for _receiver, part in account_exporting.send(sender=None, user=bia):
        assert isinstance(part, dict)
        exported |= part
    assert exported["creation_requests"][0]["text"] == TEXT
    account_deleting.send(sender=None, user_id=bia.pk)
    report.refresh_from_db()
    assert (report.reporter_id, report.text, report.payload) == (None, "", {})
    assert not moderation.queue().exists()
