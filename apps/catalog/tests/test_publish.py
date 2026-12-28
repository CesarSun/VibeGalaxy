"""E-F4.2 part 1 (D-081): start, draft, proof, review, page, account deletion."""

from __future__ import annotations

from collections.abc import Callable
from contextlib import AbstractContextManager
from io import BytesIO
from pathlib import Path
from typing import Any

import pytest
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from django.test import Client
from PIL import Image

from apps.audit.models import AuditLog
from apps.catalog import links, services
from apps.catalog.models import DistributionLink, Need, OwnershipHistory, Product
from apps.creators import services as creators
from apps.creators import teams
from apps.creators.models import CreatorMembership, CreatorProfile, DomainVerification
from apps.creators.tests.test_profiles import account, client_for, named, url
from apps.identity import services as identity
from apps.identity.models import User
from apps.integrations.services import FetchRefused, Page
from apps.moderation import services as moderation
from apps.moderation.models import ModerationCase

pytestmark = pytest.mark.django_db
Capture = Callable[..., AbstractContextManager[list[Callable[[], Any]]]]
DESCRIPTION = "Uma planilha simples para quem quer saber para onde o dinheiro vai todo mês."


class Web:
    """The outside world: no test here ever opens a real page."""

    def __init__(self) -> None:
        self.pages: dict[str, str | FetchRefused] = {}
        self.asked: list[str] = []

    def fetch(self, address: str, **kwargs: Any) -> Page:
        self.asked.append(address)
        found = self.pages.get(address)
        if isinstance(found, FetchRefused):
            raise found
        return Page(url=address, status=200 if found is not None else 404, text=found or "")


@pytest.fixture(autouse=True)
def web(monkeypatch: pytest.MonkeyPatch) -> Web:
    fake = Web()
    monkeypatch.setattr("apps.integrations.services.fetch", fake.fetch)
    return fake


@pytest.fixture
def ana() -> User:
    user = account()
    named(user)
    return user


@pytest.fixture
def moderator() -> User:
    return account("mod@example.test", "moderator")


def changes(product: Product, **over: Any) -> services.DraftChanges:
    data: dict[str, Any] = {
        "link": product.official_url,
        "name": "Controle de Gastos",
        "format": "file",
        "macros": "no",
        "tagline": "Veja para onde vai o seu dinheiro",
        "description": DESCRIPTION,
        "language": "pt-br",
        "price_model": "free",
    }
    genre = (data | over)["format"] == "game"
    data["needs"] = (str(Need.objects.get(key="puzzle" if genre else "money").pk),)
    return services.DraftChanges(**(data | over))


def ready(user: User, address: str = "https://gastos.example/app", **over: Any) -> Product:
    product, _ = services.start(user, address, mine=True)
    product = services.save_draft(product, changes(product, **over), actor=user)
    return services.ask_proof_review(product, "page_code", "", actor=user)


def decide(product: Product, judge: User, decision: str = "approve") -> None:
    case = moderation.queue().get(target_id=product.pk)
    reason = "meets_rules" if decision == "approve" else "incomplete"
    moderation.decide(case, decision, reason, actor_id=judge.pk, note="Explique melhor")
    product.refresh_from_db()


def live(user: User, judge: User, address: str = "https://gastos.example/app", **over: Any) -> Product:
    product = services.submit(ready(user, address, **over), actor=user)
    decide(product, judge)
    return product


def refusal(action: Callable[[], Any]) -> str:
    with pytest.raises(services.PublishRefused) as error:
        action()
    return error.value.code


def html_of(response: Any) -> str:
    return str(response.content.decode())


# --- Links ------------------------------------------------------------


@pytest.mark.parametrize(
    ("raw", "normalized"),
    [
        ("Example.com", "example.com"),
        ("https://www.example.com/App/?utm_source=x&b=2&a=1#top", "example.com/App?a=1&b=2"),
        ("https://github.com/Ana/Gastos.git", "github.com/ana/gastos"),
        ("https://github.com/ana/gastos/releases/tag/v1", "github.com/ana/gastos"),
        ("https://gitlab.com/ana/apps/gastos/-/tree/main", "gitlab.com/ana/apps/gastos"),
        ("https://www.amazon.com.br/Livro-X/dp/B0ABCDEFGH/ref=sr_1_1?qid=9", "amazon.com.br/dp/B0ABCDEFGH"),
    ],
)
def test_same_creation_has_one_form(raw: str, normalized: str) -> None:
    link = links.parse(raw)
    assert link is not None
    assert link.normalized == normalized


@pytest.mark.parametrize(
    "raw",
    [
        "javascript:alert(1)",
        "ftp://a.com",
        "localhost",
        "http://127.0.0.1/",
        "http://[::1]/",
        "a.com:5433",
        "https://u:p@a.com",
        "https://a b.com",
        "x" * 600 + ".com",
    ],
)
def test_strange_links_are_refused(raw: str) -> None:
    assert links.parse(raw) is None


def test_the_code_only_counts_in_the_page_header() -> None:
    tag = '<meta name="vibegalaxy" content="vg-1">'
    assert links.has_site_code(f"<html><head>{tag}</head><body></body></html>", "vg-1")
    assert not links.has_site_code(f"<html><head></head><body>{tag}</body></html>", "vg-1")
    assert not links.has_site_code(f"<html><head></head>{tag}</html>", "vg-1")
    assert not links.has_site_code(f"<head><!-- {tag} --></head>", "vg-1")
    assert not links.has_site_code(f"<head>{tag}</head>", "vg-2")


# --- Start ------------------------------------------------------------


def test_start_fills_the_name_from_the_page_and_never_the_description(ana: User, web: Web) -> None:
    web.pages["https://gastos.example"] = (
        '<head><title>Gastos | Home</title><meta name="description" content="copy"></head>'
    )
    response = client_for(ana).post(
        url("catalog:start"), {"link": "https://gastos.example", "mine": "yes", "money": "wants"}
    )
    product = Product.objects.get()
    assert response["Location"] == url("catalog:draft", product.pk)
    assert (product.name, product.publication_mode, product.money_intent) == ("Gastos", "official", "wants")
    assert product.link_ok is True
    assert services.original(product).description == ""


def test_start_needs_an_account(client: Client) -> None:
    assert client.get(url("catalog:start")).status_code == 302


def test_same_link_continues_the_same_draft(ana: User) -> None:
    first, created = services.start(ana, "https://gastos.example", mine=True)
    second, again = services.start(ana, "https://www.gastos.example/?utm_source=x", mine=True)
    assert (created, again, first.pk) == (True, False, second.pk)


def test_suggesting_needs_a_standard_account(ana: User) -> None:
    assert refusal(lambda: services.start(ana, "https://a.example", mine=False)) == "level"
    ana.level = "standard"
    ana.save()
    product, _ = services.start(ana, "https://a.example", mine=False, money="sells", sales_url="b.example")
    assert product.publication_mode == "community"
    assert product.creator is None
    assert product.money_intent == ""  # no money on community pages
    assert services.link_of(product, "sales") is None


def test_link_already_live_points_to_the_page(ana: User, moderator: User) -> None:
    product = live(ana, moderator)
    page = client_for(account("bia@example.test"))
    html = html_of(page.post(url("catalog:start"), {"link": "gastos.example/app/", "mine": "yes"}))
    assert "already on VibeGalaxy" in html
    assert url("catalog:product", product.slug) in html


def test_drafts_and_checks_have_limits(ana: User, web: Web, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(services, "MAX_DRAFTS", 2)
    monkeypatch.setattr(services, "CHECKS_PER_HOUR", 1)
    services.start(ana, "https://a.example", mine=True)
    services.start(ana, "https://b.example", mine=True)
    assert web.asked == ["https://a.example"]
    assert refusal(lambda: services.start(ana, "https://c.example", mine=True)) == "too_many_drafts"


# --- Draft ------------------------------------------------------------


def test_draft_saves_incomplete_and_lists_what_is_missing(ana: User) -> None:
    product, _ = services.start(ana, "https://gastos.example", mine=True)
    page = client_for(ana)
    page.post(
        url("catalog:draft", product.pk),
        {
            "link": "https://gastos.example",
            "name": "Gastos",
            "format": "file",
            "tagline": "",
            "money": "sells",
        },
    )
    product.refresh_from_db()
    missing = {task.key for task in services.checklist(product) if not task.done}
    assert missing == {"needs", "tagline", "description", "macros", "sales_url"}
    assert refusal(lambda: services.submit(product, actor=ana)) == "incomplete"
    assert page.get(url("catalog:draft", product.pk)).status_code == 200


def test_error_keeps_what_was_typed(ana: User) -> None:
    product, _ = services.start(ana, "https://gastos.example", mine=True)
    data = {
        "link": "https://gastos.example",
        "name": "Typed name",
        "money": "sells",
        "sales_url": "not a link",
    }
    html = html_of(client_for(ana).post(url("catalog:draft", product.pk), data))
    assert "Typed name" in html
    assert "Enter a valid link" in html
    product.refresh_from_db()
    assert product.name != "Typed name"


def test_other_people_never_reach_a_draft(ana: User, moderator: User) -> None:
    product, _ = services.start(ana, "https://gastos.example", mine=True)
    for stranger in (account("bia@example.test"), moderator):
        page = client_for(stranger)
        for name in ("detail", "draft", "proof", "preview"):
            assert page.get(url(f"catalog:{name}", product.pk)).status_code == 404, name
        for name in ("submit", "withdraw", "contest", "money", "delete"):
            assert page.post(url(f"catalog:{name}", product.pk), {"confirm": "yes"}).status_code == 404, name
        with pytest.raises(services.PublishRefused, match="forbidden"):
            services.save_draft(product, changes(product), actor=stranger)
    assert Product.objects.filter(pk=product.pk).exists()


def test_cover_is_reprocessed_replaced_and_erased(
    ana: User, settings: Any, tmp_path: Path, django_capture_on_commit_callbacks: Capture
) -> None:
    settings.MEDIA_ROOT = tmp_path
    product, _ = services.start(ana, "https://gastos.example", mine=True)
    raw = BytesIO()
    Image.new("RGB", (900, 900), "red").save(raw, "PNG")
    data = {"link": "https://gastos.example", "name": "Gastos", "format": "file"}

    def send(content: bytes) -> None:
        with django_capture_on_commit_callbacks(execute=True):
            cover = SimpleUploadedFile("a.png", content)
            client_for(ana).post(url("catalog:draft", product.pk), {**data, "cover": cover})

    send(raw.getvalue())
    send(raw.getvalue())
    files = list(tmp_path.rglob("*.webp"))
    assert len(files) == 1
    with Image.open(files[0]) as image:
        assert image.size == services.COVER_SIZE
    send(b"not an image")
    assert len(list(tmp_path.rglob("*.webp"))) == 1
    with django_capture_on_commit_callbacks(execute=True):
        services.delete_draft(product, actor=ana)
    assert list(tmp_path.rglob("*.webp")) == []


# --- Proof ------------------------------------------------------------


def head(code: str) -> str:
    return f'<html><head><meta name="vibegalaxy" content="{code}"></head><body></body></html>'


def test_site_code_proves_the_site_and_the_next_creations(ana: User, web: Web) -> None:
    product, _ = services.start(ana, "https://gastos.example/app", mine=True)
    assert services.proof_methods(product)[0] == "site_code"
    assert refusal(lambda: services.check_proof(product, "site_code", actor=ana)) == "proof_unreachable"
    web.pages["https://gastos.example/"] = head("vg-someone-else")
    web.pages["https://gastos.example/app"] = head("vg-someone-else")
    assert refusal(lambda: services.check_proof(product, "site_code", actor=ana)) == "proof_not_found"
    web.pages["https://gastos.example/"] = head(product.proof_code)
    assert services.check_proof(product, "site_code", actor=ana).proof_status == "verified"
    assert DomainVerification.objects.get().target == "gastos.example"
    again, _ = services.start(ana, "https://gastos.example/other", mine=True)
    assert again.proof_status == "verified"
    subdomain, _ = services.start(ana, "https://x.gastos.example/", mine=True)
    assert subdomain.proof_status == "none"
    other = account("bia@example.test")
    assert services.start(other, "https://gastos.example/b", mine=True)[0].proof_status == "none"


def test_proof_instructions_show_the_header_tags(ana: User, client: Client) -> None:
    product, _ = services.start(ana, "https://gastos.example/", mine=True)
    client.force_login(ana)
    page = client.get(f"/pt-br/accounts/creations/{product.pk}/proof/").content.decode()
    assert "entre &lt;head&gt; e &lt;/head&gt;" in page


def test_code_on_one_page_does_not_prove_the_whole_site(ana: User, web: Web) -> None:
    product, _ = services.start(ana, "https://shared.example/ana", mine=True)
    web.pages["https://shared.example/"] = "<head></head>"
    web.pages["https://shared.example/ana"] = head(product.proof_code)
    services.check_proof(product, "site_code", actor=ana)
    assert DomainVerification.objects.get().target == "shared.example/ana"
    for address in ("https://shared.example/bia", "https://shared.example/ana2"):
        assert services.start(ana, address, mine=True)[0].proof_status == "none"


def test_repository_file_proves_the_repository(ana: User, web: Web) -> None:
    product, _ = services.start(ana, "https://github.com/Ana/Gastos", mine=True)
    assert services.proof_methods(product)[0] == "repo_file"
    assert product.name == "gastos"
    web.pages["https://raw.githubusercontent.com/ana/gastos/HEAD/vibegalaxy.txt"] = f"{product.proof_code}\n"
    assert services.check_proof(product, "repo_file", actor=ana).proof_status == "verified"
    assert refusal(lambda: services.check_proof(product, "site_code", actor=ana)) == "invalid"


def test_private_repository_asks_a_person(ana: User, web: Web) -> None:
    product, _ = services.start(ana, "https://github.com/Ana/Segredo", mine=True)
    assert refusal(lambda: services.check_proof(product, "repo_file", actor=ana)) == "proof_file_missing"
    web.pages["https://raw.githubusercontent.com/ana/segredo/HEAD/vibegalaxy.txt"] = "other text"
    assert refusal(lambda: services.check_proof(product, "repo_file", actor=ana)) == "proof_file_missing"
    product.link_ok = False  # GitHub answers 404 to everyone else: private or gone
    product.save()
    assert services.proof_methods(product) == []
    assert refusal(lambda: services.check_proof(product, "repo_file", actor=ana)) == "invalid"


def test_store_page_never_offers_an_automatic_way(ana: User) -> None:
    product, _ = services.start(ana, "https://ana.itch.io/jogo", mine=True)
    assert services.proof_methods(product) == ["page_code"]
    assert refusal(lambda: services.check_proof(product, "site_code", actor=ana)) == "invalid"


def test_changing_the_link_drops_the_proof(ana: User) -> None:
    product = ready(ana)
    product = services.save_draft(product, changes(product, link="https://famous.example"), actor=ana)
    assert product.proof_status == "none"


def test_proof_problems_are_explained(ana: User, web: Web) -> None:
    product, _ = services.start(ana, "https://gastos.example", mine=True)
    page = client_for(ana)
    for code, text in (("other_site", "leads to another site"), ("unreachable", "open the page")):
        for address in ("https://gastos.example/", "https://gastos.example"):
            web.pages[address] = FetchRefused(code)
        assert text in html_of(page.post(url("catalog:proof", product.pk), {"method": "site_code"}))
    assert refusal(lambda: services.ask_proof_review(product, "manual", "x" * 30, actor=ana)) == "invalid"


# --- Review ------------------------------------------------------------


def test_the_database_refuses_official_without_proof(ana: User) -> None:
    product = services.submit(ready(ana), actor=ana)
    with pytest.raises(IntegrityError), transaction.atomic():
        Product.objects.filter(pk=product.pk).update(status="published", proof_status="none")


def test_the_badge_is_optional(ana: User, moderator: User, web: Web) -> None:
    plain, _ = services.start(ana, "https://plain.example", mine=True)
    plain = services.submit(services.save_draft(plain, changes(plain), actor=ana), actor=ana)
    proven, _ = services.start(ana, "https://proven.example", mine=True)
    proven = services.save_draft(proven, changes(proven, name="Outra"), actor=ana)
    web.pages["https://proven.example/"] = head(proven.proof_code)
    proven = services.submit(services.check_proof(proven, "site_code", actor=ana), actor=ana)
    assert [case.target_id for case in moderation.queue()] == [proven.pk, plain.pk]  # verified first
    presented = services.present_product(moderation.queue().get(target_id=plain.pk))
    assert presented is not None
    assert presented.confirm
    decide(plain, moderator)
    decide(proven, moderator)
    plain.refresh_from_db()
    proven.refresh_from_db()
    assert (plain.status, plain.proof_status, plain.proof_method) == ("published", "verified", "manual")
    assert not services.has_badge(plain)
    assert services.has_badge(proven)
    page = Client()
    badge = "This person proved that the creation is theirs."  # the seal beside the creator's name
    assert badge not in html_of(page.get(url("catalog:product", plain.slug)))
    assert badge in html_of(page.get(url("catalog:product", proven.slug)))


def test_whole_path_through_the_screens(
    ana: User, moderator: User, client: Client, django_capture_on_commit_callbacks: Capture
) -> None:
    product = services.submit(ready(ana), actor=ana)
    address = url("catalog:product", product.slug)
    assert product.slug == "controle-de-gastos"
    assert client.get(address).status_code == 404  # not public yet
    team = client_for(moderator)
    assert team.get(url("catalog:preview", product.pk)).status_code == 200
    case = ModerationCase.objects.get()
    assert product.proof_code in html_of(team.get(url("moderation:queue") + f"?id={case.pk}"))
    team.post(url("moderation:decide", case.pk), {"decision": "approve"})
    product.refresh_from_db()
    assert product.status == "in_review"  # the proof box was not ticked
    with django_capture_on_commit_callbacks(execute=True):
        team.post(url("moderation:decide", case.pk), {"decision": "approve", "confirm": "yes"})
    product.refresh_from_db()
    assert (product.status, product.proof_status) == ("published", "verified")
    assert "is live" in mail.outbox[0].subject
    assert mail.outbox[0].to == [ana.email]
    response = client.get(address)
    assert response.status_code == 200
    assert "public" in response["Cache-Control"]
    assert "Official page" in html_of(response)
    assert "Controle de Gastos" in html_of(client.get(url("creators:profile", "analima")))
    assert "Controle de Gastos" in html_of(client_for(ana).get(url("catalog:mine")))
    assert AuditLog.objects.filter(action="product.published", actor_id=moderator.pk).exists()


def test_refused_changes_and_goes_again(
    ana: User, moderator: User, django_capture_on_commit_callbacks: Capture
) -> None:
    product = services.submit(ready(ana), actor=ana)
    case = ModerationCase.objects.get()
    team = client_for(moderator)
    team.post(url("moderation:decide", case.pk), {"decision": "reject", "reason": "incomplete"})
    case.refresh_from_db()
    assert case.status == "open"  # a refusal always says what to change
    refuse = {"decision": "reject", "reason": "incomplete", "note": "Falta dizer o preço"}
    with django_capture_on_commit_callbacks(execute=True):
        team.post(url("moderation:decide", case.pk), refuse)
    assert "Falta dizer o preço" in str(mail.outbox[0].body)
    assert "Falta dizer o preço" in html_of(client_for(ana).get(url("catalog:detail", product.pk)))
    product = services.save_draft(product, changes(product, price_model="paid"), actor=ana)
    product = services.submit(product, actor=ana)
    decide(product, moderator)
    assert product.status == "published"


def test_contest_locks_and_can_be_accepted(ana: User, moderator: User) -> None:
    product = services.submit(ready(ana), actor=ana)
    decide(product, moderator, "reject")
    client_for(ana).post(url("catalog:contest", product.pk), {"text": "Está tudo lá"})
    assert services.contest_state(product) == "contested"
    assert refusal(lambda: services.save_draft(product, changes(product), actor=ana)) == "contested"
    page = client_for(moderator).get(url("moderation:queue") + f"?id={moderation.queue().get().pk}")
    assert "Está tudo lá" in html_of(page)
    decide(product, moderator)
    assert product.status == "published"


def test_contest_only_once(ana: User, moderator: User) -> None:
    product = services.submit(ready(ana), actor=ana)
    decide(product, moderator, "reject")
    services.contest(product, "Por favor", actor=ana)
    decide(product, moderator, "reject")
    assert services.contest_state(product) == "final"
    assert refusal(lambda: services.contest(product, "De novo", actor=ana)) == "nothing_to_contest"


def test_withdrawn_cannot_be_approved_later(ana: User, moderator: User) -> None:
    product = services.submit(ready(ana), actor=ana)
    old = ModerationCase.objects.get()
    client_for(ana).post(url("catalog:withdraw", product.pk))
    product.refresh_from_db()
    assert product.status == "draft"
    services.submit(product, actor=ana)
    with pytest.raises(moderation.ModerationRefused):
        moderation.decide(old, "approve", "meets_rules", actor_id=moderator.pk)
    product.refresh_from_db()
    assert product.status == "in_review"


def test_nobody_approves_their_own_except_the_super_admin(moderator: User) -> None:
    named(moderator, "Mod", "modmod")
    product = services.submit(ready(moderator), actor=moderator)
    case = ModerationCase.objects.get()
    client_for(moderator).post(url("moderation:decide", case.pk), {"decision": "approve", "confirm": "yes"})
    product.refresh_from_db()
    case.refresh_from_db()
    assert (product.status, case.status) == ("in_review", "open")
    moderator.is_superuser = True
    moderator.save()
    decide(product, moderator)
    assert product.status == "published"


def test_two_people_cannot_send_the_same_link(ana: User) -> None:
    bia = account("bia@example.test")
    named(bia, "Bia", "biabia")
    second = ready(bia)
    services.submit(ready(ana), actor=ana)
    assert refusal(lambda: services.submit(second, actor=bia)) == "duplicate_waiting"


def test_queue_is_only_for_who_moderates(ana: User, moderator: User) -> None:
    curator = account("cur@example.test", "curator")
    assert client_for(ana).get(url("moderation:queue")).status_code == 403
    assert client_for(curator).get(url("moderation:queue")).status_code == 403
    assert client_for(moderator).get(url("moderation:queue")).status_code == 200


def test_contested_classification_can_be_decided_in_the_queue(ana: User, moderator: User) -> None:
    profile = creators.correct_classification(
        CreatorProfile.objects.get(personal_user=ana), "startup", actor=moderator
    )
    creators.contest_classification(profile, "Trabalho só", actor=ana)
    case = moderation.queue().get()
    team = client_for(moderator)
    assert "Trabalho só" in html_of(team.get(url("moderation:queue") + f"?id={case.pk}"))
    team.post(url("moderation:decide", case.pk), {"decision": "approve"})
    profile.refresh_from_db()
    assert profile.classification == "pending"


# --- The page ------------------------------------------------------------


def test_page_escapes_what_people_write_and_shows_the_sales_link(
    ana: User, moderator: User, client: Client
) -> None:
    product = live(
        ana,
        moderator,
        name="<script>x</script>",
        description="<img src=x onerror=1> " + DESCRIPTION,
        money="sells",
        sales_url="https://ana.gumroad.com/l/gastos",
    )
    html = html_of(client.get(url("catalog:product", product.slug)))
    assert "<script>x" not in html
    assert "<img src=x" not in html
    assert "Buy or support on Gumroad" in html
    assert 'rel="nofollow ugc noopener"' in html


def test_community_page_names_no_account(moderator: User, client: Client) -> None:
    bia = account("bia@example.test")
    bia.level = "standard"
    bia.save()
    named(bia, "Bia Costa", "biacosta")
    product, _ = services.start(bia, "https://achado.example", mine=False)
    product = services.save_draft(product, changes(product, credit="Zé do App"), actor=bia)
    product = services.submit(product, actor=bia)
    decide(product, moderator)
    html = html_of(client.get(url("catalog:product", product.slug)))
    assert "Community page" in html
    assert "Zé do App" in html
    assert "Bia Costa" not in html
    assert product.creator is not None
    assert product.creator.kind == "unclaimed"
    assert "Zé do App" not in html_of(client.get(url("creators:directory")))


def test_directory_only_completes_with_empty_profiles(
    ana: User, moderator: User, monkeypatch: pytest.MonkeyPatch
) -> None:
    named(account("bia@example.test"), "Bia", "biabia")
    live(ana, moderator)
    assert [p.handle for p in creators.directory()] == ["analima", "biabia"]
    monkeypatch.setattr(creators, "MIN_WITH_WORKS", 1)
    assert [p.handle for p in creators.directory()] == ["analima"]


def test_money_answer_can_change_but_not_add_a_link(ana: User, moderator: User) -> None:
    product = live(ana, moderator)
    page = client_for(ana)
    for answer in ("wants", "sells"):
        page.post(url("catalog:money", product.pk), {"money": answer})
        product.refresh_from_db()
        assert product.money_intent == "wants"


# --- Teams and account ------------------------------------------------------------


def test_publishing_as_a_team_needs_a_role_in_it(ana: User) -> None:
    team = CreatorProfile.objects.create(kind="team", handle="pixel", display_name="Pixel")

    def start() -> Product:
        return services.start(ana, "https://a.example", mine=True, profile_id=team.pk)[0]

    assert refusal(start) == "invalid"
    membership = CreatorMembership.objects.create(user=ana, profile=team, role="member")
    assert refusal(start) == "invalid"
    membership.role = "admin"
    membership.save()
    assert start().creator == team


def test_who_leaves_the_team_leaves_its_creations(ana: User) -> None:
    team = teams.create(ana, "Pixel", "pixel")
    rui = account("rui@example.test")
    named(rui, "Rui Alves", "ruialves")
    teams.answer(rui, teams.invite(team, "ruialves", "admin", actor=ana).pk, accept=True)
    draft, _ = services.start(rui, "https://a.example", mine=True, profile_id=team.pk)
    own, _ = services.start(rui, "https://b.example", mine=True)
    page = client_for(rui).get(url("catalog:start"), {"as": team.pk})
    assert f'<option value="{team.pk}" selected>' in html_of(page)
    assert set(services.managed(rui)) == {draft, own}
    assert set(services.managed(ana)) == {draft}
    teams.leave(team, actor=rui)
    assert set(services.managed(rui)) == {own}
    assert client_for(rui).get(url("catalog:draft", draft.pk)).status_code == 404
    assert services.is_own(rui, draft)  # but still can't judge what they sent
    assert refusal(lambda: services.save_draft(draft, changes(draft), actor=rui)) == "forbidden"


def test_a_member_never_judges_what_is_the_teams(ana: User, moderator: User) -> None:
    named(moderator, "Mod", "modperson")
    team = teams.create(ana, "Pixel", "pixel")
    draft, _ = services.start(ana, "https://a.example", mine=True, profile_id=team.pk)
    assert not services.is_own(moderator, draft)
    teams.answer(moderator, teams.invite(team, "modperson", "member", actor=ana).pk, accept=True)
    assert services.is_own(moderator, draft)
    assert draft not in services.managed(moderator)


def test_closing_the_team_keeps_its_published_pages(ana: User, moderator: User, client: Client) -> None:
    team = teams.create(ana, "Pixel", "pixel")
    kept = live(ana, moderator, money="sells", sales_url="https://ana.gumroad.com/l/x")
    Product.objects.filter(pk=kept.pk).update(creator=team, managed_by=team)
    draft, _ = services.start(ana, "https://b.example", mine=True, profile_id=team.pk)
    mine, _ = services.start(ana, "https://c.example", mine=True)
    teams.close(team, actor=ana)
    kept.refresh_from_db()
    assert not Product.objects.filter(pk=draft.pk).exists()
    assert Product.objects.filter(pk=mine.pk).exists()
    assert (kept.status, kept.publication_mode, kept.managed_by) == ("published", "community", None)
    assert not kept.links.filter(role=DistributionLink.Role.SALES).exists()
    assert OwnershipHistory.objects.get().reason == "team_closed"
    assert client.get(url("catalog:product", kept.slug)).status_code == 200


def test_deleting_the_account_keeps_the_page_without_the_person(
    ana: User, moderator: User, client: Client
) -> None:
    kept = live(ana, moderator, money="sells", sales_url="https://ana.gumroad.com/l/x")
    waiting = services.submit(ready(ana, "https://b.example", name="Outra"), actor=ana)
    draft, _ = services.start(ana, "https://c.example", mine=True)
    exported = identity.export_account(ana)
    assert {c["name"] for c in exported["creations"]} >= {"Controle de Gastos", "Outra"}
    identity.delete_account(ana)
    kept.refresh_from_db()
    assert not Product.objects.filter(pk__in=[waiting.pk, draft.pk]).exists()
    assert not moderation.queue().exists()
    assert (kept.status, kept.publication_mode, kept.submitted_by) == ("published", "community", None)
    assert not kept.links.filter(role=DistributionLink.Role.SALES).exists()
    assert OwnershipHistory.objects.get().reason == "account_deleted"
    assert "Ana Lima" not in html_of(client.get(url("catalog:product", kept.slug)))
