"""Accessibility gate (D-076): axe-core in a real browser over the main screens (light, dark, phone).

Needs the pinned tools (python scripts/tools.py fetch) and Chromium
(PLAYWRIGHT_BROWSERS_PATH=.tools/browsers python -m playwright install chromium-headless-shell).
Skipped when either is missing, so a fresh clone still runs the rest of the suite.
"""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path
from typing import Any, Literal
from unittest.mock import patch

import pytest
from django.contrib.auth import get_user_model
from django.contrib.sessions.models import Session
from django.contrib.staticfiles.handlers import StaticFilesHandler
from django.db import connection, transaction
from django.test import Client
from django.test.testcases import LiveServerThread
from django.utils.timezone import now

ROOT = Path(__file__).resolve().parent.parent
os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", str(ROOT / ".tools" / "browsers"))

from scripts.tools import axe_script  # noqa: E402

AXE = axe_script()
BROWSERS = Path(os.environ["PLAYWRIGHT_BROWSERS_PATH"])
if not AXE.is_file() or not any(BROWSERS.glob("chromium*")):
    pytest.skip("axe or Chromium not installed (see module docstring)", allow_module_level=True)

from playwright.sync_api import sync_playwright  # noqa: E402

PUBLIC = [
    "/pt-br/",
    "/pt-br/design/",
    "/pt-br/design/?tab=colecoes",
    "/pt-br/design/?tab=criadores",
    "/pt-br/design/?tab=perfil",
    "/pt-br/accounts/login/",
    "/pt-br/creators/",
    "/pt-br/@a11y_tester/",
    "/pt-br/@a11y_team/",
    "/pt-br/products/a11y-live/",
    "/pt-br/products/a11y-live/request/?about=fix",
    "/pt-br/products/a11y-removed/",
    "/pt-br/requests/{refused}/",
    "/pt-br/collections/",
    "/pt-br/?platform=windows&recommended=1",
    "/pt-br/creators/?makes=software",
    "/pt-br/collections/{collection}/",
    "/pt-br/@a11y_guest1/?tab=recommendations",
    "/pt-br/terms/",
    "/pt-br/how-it-works/",
    "/pt-br/accounts/feedback/",
    "/pt-br/accounts/signup/?invite={invite}",
    "/pt-br/accounts/request-invite/",
    "/pt-br/messages/spam/expired/",
]
SIGNED_IN = [
    "/pt-br/accounts/",
    "/pt-br/accounts/settings/",
    "/pt-br/manage/",
    "/pt-br/manage/invites/",
    "/pt-br/manage/accounts/",
    "/pt-br/manage/team/",
    "/pt-br/manage/activity/",
    "/pt-br/manage/switches/",
    "/pt-br/accounts/welcome/",
    "/pt-br/accounts/profile/",
    "/pt-br/accounts/profile/site/?url=https://example.com",
    "/pt-br/accounts/profile/site/?url=https://proven.example",
    "/pt-br/accounts/teams/{team}/",
    "/pt-br/accounts/teams/{team}/profile/",
    "/pt-br/manage/profiles/",
    "/pt-br/publish/",
    "/pt-br/accounts/creations/",
    "/pt-br/accounts/creations/{draft}/",
    "/pt-br/accounts/creations/{draft}/draft/",
    "/pt-br/accounts/creations/{draft}/proof/",
    "/pt-br/accounts/creations/{github}/draft/",
    "/pt-br/accounts/creations/{private}/draft/",
    "/pt-br/accounts/creations/{rejected}/",
    "/pt-br/accounts/creations/{live}/",
    "/pt-br/accounts/creations/{live}/preview/",
    "/pt-br/accounts/creations/{removed}/",
    "/pt-br/manage/moderation/?id={case}",
    "/pt-br/manage/moderation/?id={request}",
    "/pt-br/manage/categories/",
    "/pt-br/manage/numbers/searches/",
    "/pt-br/manage/categories/?new=genre",
    "/pt-br/manage/creations/{live}/fix/?case={request}",
    "/pt-br/manage/collections/",
    "/pt-br/manage/featured/",
    "/pt-br/collections/{collection}/edit/?q=a11y",
    "/pt-br/collections/{collection}/follow/",
    "/pt-br/manage/collections/add/a11y-live/",
    "/pt-br/manage/feedback/",
    "/pt-br/accounts/conversations/",
    "/pt-br/accounts/conversations/{talk}/",
    "/pt-br/manage/invites/requests/",
    "/pt-br/manage/numbers/beta/",
]
GITHUB = {
    "id": 7,
    "owner": "ana",
    "owner_id": 1,
    "name": "agenda-facil",
    "url": "https://github.com/ana/agenda-facil",
    "description": "A simple calendar for hair salons",
    "homepage": "https://agenda.example",
    "license": "MIT",
    "stars": 128,
    "pushed_at": "2026-12-18T10:00:00Z",
    "archived": False,
    "version": "2.3",
    "platforms": ["windows", "linux"],
    "downloads": True,
}
GUEST = [
    "/pt-br/accounts/",
    "/pt-br/accounts/teams/new/",
    "/pt-br/products/a11y-live/recommend/",
    "/pt-br/products/a11y-live/save/",
    "/pt-br/@a11y_tester/contact/?from=a11y-live",
]  # someone with an invitation and no team
VIEWS: list[tuple[Literal["light", "dark"], int]] = [("light", 1280), ("dark", 1280), ("light", 390)]
Server = tuple[str, str, dict[str, int | str]]  # address, session, ids of the creations
TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]


def _violations(page: Any) -> list[str]:
    page.add_script_tag(path=str(AXE))
    result = page.evaluate("tags => axe.run(document, {runOnly: {type: 'tag', values: tags}})", TAGS)
    return [
        f"{v['id']}: {node['target']} {node.get('failureSummary', '')[:160]}"
        for v in result["violations"]
        for node in v["nodes"]
    ]


def _pick_page(page: Any, base_url: str) -> None:
    """The list of projects only shows up after someone pastes a whole GitHub profile."""
    from apps.integrations.services import Repository

    found = [
        Repository(f"github:{n}", name, f"https://github.com/ana/{name}", text, now())
        for n, name, text in ((7, "agenda-facil", "A simple calendar"), (8, "stock", ""))
    ]
    with patch("apps.integrations.services.list_github", return_value=found):
        page.goto(f"{base_url}/pt-br/publish/")
        page.fill("#f-link", "github.com/ana")
        page.click("form.vg-form button[type=submit]")
        page.wait_for_selector(".vg-picks")


def _creations(user: Any) -> dict[str, int | str]:
    """One creation in each state, without opening any outside page."""
    from apps.catalog import requests, sources
    from apps.catalog import services as catalog
    from apps.catalog.models import Need, Product
    from apps.creators.models import CreatorProfile
    from apps.integrations.services import FetchRefused, Page, SourceSnapshot
    from apps.moderation import services as moderation

    def make(name: str, decision: str = "", **extra: Any) -> int:
        product, _ = catalog.start(user, f"https://{name}.example/", mine=True)
        changes = catalog.DraftChanges(
            link=product.official_url,
            name=f"A11y {name}",
            format="software",
            tagline="Testing the page",
            description="A description long enough to be sent for review.",
            language="pt-br",
            platforms=("web",),
            needs=(str(Need.objects.get(key="money").pk),),
            tri={"runs_in_browser": "yes"},
            **extra,
        )
        product = catalog.save_draft(product, changes, actor=user)
        if decision:
            catalog.ask_proof_review(product, "page_code", "", actor=user)
            catalog.submit(product, actor=user)
        if decision in ("approve", "reject"):
            case = moderation.queue().get(target_id=product.pk)
            reason = "meets_rules" if decision == "approve" else "incomplete"
            moderation.decide(case, decision, reason, actor_id=user.pk, note="Say the price")
        return product.pk

    with patch("apps.integrations.services.fetch", side_effect=FetchRefused("unreachable")):
        ids: dict[str, int | str] = {
            "draft": make("draft"),
            "rejected": make("rejected", "reject"),
            "live": make("live", "approve", money="sells", sales_url="https://shop.example/"),
            "waiting": make("waiting", "wait"),
            "removed": make("removed", "approve"),
        }
        # Three more by other people, so the showcases of Explore and of the page appear (E-F4.5).
        more = [make(f"more{n}", "approve") for n in range(3)]
    others = CreatorProfile.objects.filter(handle__in=["a11y_guest0", "a11y_guest1", "a11y_team"])
    for pk, profile in zip(more, others, strict=True):
        Product.objects.filter(pk=pk).update(creator=profile)
    ids["case"] = moderation.queue().get().pk

    def ask(which: str, topic: str, decision: str = "") -> Any:
        report = requests.send(
            Product.objects.get(pk=ids[which]), topic, "Something is not right", email="b@example.com"
        )
        if decision:
            moderation.decide(report.case, decision, "other_rule", actor_id=user.pk, note="Checked")
        return report

    # A draft filled from GitHub, and a live page with the facts at the end (E-F4.3).
    source = SourceSnapshot.objects.create(
        source_key="github:7", data=GITHUB, fetched_at=now(), checked_at=now()
    )
    with (
        patch("apps.integrations.services.fetch", return_value=Page(url="", status=200, text="")),
        patch("apps.integrations.services.read_github", return_value=source),
    ):
        ids["github"] = sources.begin(user, str(GITHUB["url"]), mine=True)[0].pk
    Product.objects.filter(pk=ids["live"]).update(source=source)
    ids["private"] = catalog.start(user, "https://github.com/ana/secret", mine=True)[0].pk
    Product.objects.filter(pk=ids["private"]).update(link_ok=False)

    ask("removed", "creator", "approve")
    ids["refused"] = requests.token_of(ask("live", "creator", "reject"))
    ids["request"] = ask("live", "wrong").case_id
    return ids


def _team(owner: Any) -> list[Any]:
    """A team with an administrator, an open invitation, and an invitation for the owner."""
    from apps.creators import services as creators
    from apps.creators import teams

    guests = []
    for n in range(2):
        guest = get_user_model().objects.create_user(
            email=f"a11y{n}@example.com", password="not-a-secret-a11y"
        )
        creators.set_identity(
            creators.ensure_personal_profile(guest), f"Guest {n}", f"a11y_guest{n}", actor=guest
        )
        guests.append(guest)
    team = teams.create(owner, "A11y Team", "a11y_team")
    first = teams.invite(team, "a11y_guest0", "admin", actor=owner)
    teams.answer(guests[0], first.pk, accept=True)
    teams.invite(team, "a11y_guest1", "member", actor=owner)
    return guests


def _shared(owner: Any, guests: list[Any]) -> str:
    """A published collection, a saved creation and a recommendation (E-F4.8)."""
    from apps.catalog.models import Product
    from apps.collections import services as collections
    from apps.engagement import services as engagement
    from apps.identity.models import Level

    live = Product.objects.get(slug="a11y-live")
    collection = collections.create(owner, "Para começar", "Escolhas da equipe")
    collections.add(collection, owner, live, "Porque é simples")
    collections.set_status(collection, owner, "published")
    reader = guests[1]
    reader.level = Level.STANDARD
    reader.save(update_fields=["level"])
    engagement.recommend(reader, live, "Uso toda semana, é simples e rápido.")
    engagement.toggle_saved(reader, live)
    collections.toggle_follow(reader, collection)
    return str(collection.slug)


@pytest.fixture
def server(django_db_setup: None, django_db_blocker: Any) -> Iterator[Server]:
    """A live server plus a signed-in super admin session, without pytest-django's live_server.

    live_server flushes the database with TRUNCATE, which the audit log blocks on purpose (D-071).
    Here the rows are committed and removed one by one afterwards, audit entries included,
    through the super admin override; the test database ends as it started.
    """
    # pytest-django only switches to the test database when some collected test asks for it.
    # Without this guard, running this check alone would write to the development database.
    if not str(connection.settings_dict["NAME"]).startswith("test_"):
        pytest.fail("Refusing to run outside the test database. Run the whole file, not one test.")
    with django_db_blocker.unblock():
        with connection.cursor() as cursor:
            cursor.execute("SELECT coalesce(max(id), 0) FROM audit_auditlog")
            last_audit = cursor.fetchone()[0]
        user = get_user_model().objects.create_user(
            email="a11y@example.com",
            password="not-a-secret-a11y",
            is_superuser=True,
            is_staff=True,
        )
        from apps.catalog.models import Product
        from apps.collections.models import Collection
        from apps.creators import services as creators
        from apps.creators.models import CreatorProfile
        from apps.integrations.models import SourceSnapshot
        from apps.moderation.models import ModerationCase
        from apps.notifications.models import EmailOutbox

        profile = creators.ensure_personal_profile(user)
        creators.update_profile(
            profile,
            creators.ProfileChanges(
                "A11y Tester",
                "a11y_tester",
                bio="Testing",
                links=("https://example.com", "https://proven.example"),
                classification="solo",
            ),
            actor=user,
        )
        creators.mark_verified(profile, "proven.example", method="meta_tag", token="vg-test")
        guests, ids = _team(user), _creations(user)
        ids["team"] = CreatorProfile.objects.get(kind="team").pk
        ids["collection"] = _shared(user, guests)
        from apps.messaging import services as messaging

        mine = CreatorProfile.objects.get(personal_user=user)
        talk = messaging.start(guests[0], mine, "question", "Oi! Funciona sem internet?")
        messaging.reply(user, talk, "Funciona sim, sincroniza depois.")
        ids["talk"] = talk.pk
        from apps.identity.models import BetaInvite, Feedback, InviteRequest

        Feedback.objects.create(mood="bad", text="A busca é lenta", path="/pt-br/")
        Feedback.objects.create(mood="great", email="visita@example.com")
        ids["invite"] = BetaInvite.objects.create(email="convite@example.com").code
        InviteRequest.objects.create(email="pedido@example.com", plans="planilhas de finanças")
        client, guest = Client(), Client()
        client.force_login(user)
        guest.force_login(guests[1])
        ids["guest"] = guest.cookies["sessionid"].value
        thread = LiveServerThread("localhost", StaticFilesHandler, port=0)
        thread.daemon = True
        thread.start()
        thread.is_ready.wait()
        if thread.error:
            raise thread.error
        try:
            yield f"http://localhost:{thread.port}", client.cookies["sessionid"].value, ids
        finally:
            thread.terminate()
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute("SET LOCAL vibegalaxy.audit_override = 'on'")
                Session.objects.all().delete()
                Feedback.objects.all().delete()
                BetaInvite.objects.all().delete()
                InviteRequest.objects.all().delete()
                Collection.objects.all().delete()
                Product.objects.filter(submitted_by=user).delete()
                SourceSnapshot.objects.all().delete()
                ModerationCase.objects.all().delete()
                CreatorProfile.objects.filter(kind="team").delete()
                for account in (user, *guests):
                    EmailOutbox.objects.filter(user_id=account.pk).delete()
                    CreatorProfile.objects.filter(personal_user=account).delete()
                    account.delete()
                with connection.cursor() as cursor:
                    cursor.execute("DELETE FROM audit_auditlog WHERE id > %s", [last_audit])


@pytest.mark.django_db
def test_runs_on_the_test_database() -> None:
    """Also makes pytest-django create the test database when only this file is run."""
    assert str(connection.settings_dict["NAME"]).startswith("test_")


@pytest.mark.parametrize(("scheme", "width"), VIEWS)
def test_main_screens_have_no_axe_violations(
    server: Server, scheme: Literal["light", "dark"], width: int
) -> None:
    base_url, session, ids = server

    problems: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for who, paths in (("", PUBLIC), (session, SIGNED_IN), (str(ids["guest"]), GUEST)):
            context = browser.new_context(color_scheme=scheme, viewport={"width": width, "height": 900})
            if who:
                context.add_cookies([{"name": "sessionid", "value": who, "url": base_url}])
            page = context.new_page()
            for template in paths:
                path = template.format(**ids)
                response = page.goto(base_url + path)
                assert response is not None
                assert response.status == (410 if "a11y-removed" in path else 200), path
                problems += [f"[{scheme} {width}px] {path} {v}" for v in _violations(page)]
                if page.evaluate("document.documentElement.scrollWidth > innerWidth"):
                    problems.append(f"[{scheme} {width}px] {path} scrolls sideways")
            if not who:  # the "Feedback" dialog, open (E-F4.7)
                page.goto(base_url + "/pt-br/")
                page.click(".vg-fab")
                page.wait_for_selector("#vg-feedback[open]")
                page.evaluate("Promise.all(document.getAnimations().map((a) => a.finished))")  # fully opaque
                problems += [f"[{scheme} {width}px] feedback dialog {v}" for v in _violations(page)]
            if who == session:
                _pick_page(page, base_url)
                problems += [f"[{scheme} {width}px] pick {v}" for v in _violations(page)]
            context.close()
        browser.close()
    assert not problems, "\n".join(problems)
