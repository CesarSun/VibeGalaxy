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

import pytest
from django.contrib.auth import get_user_model
from django.contrib.sessions.models import Session
from django.contrib.staticfiles.handlers import StaticFilesHandler
from django.db import connection, transaction
from django.test import Client
from django.test.testcases import LiveServerThread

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
]
SIGNED_IN = [
    "/pt-br/accounts/",
    "/pt-br/manage/",
    "/pt-br/manage/invites/",
    "/pt-br/manage/accounts/",
    "/pt-br/manage/team/",
    "/pt-br/manage/activity/",
    "/pt-br/manage/switches/",
    "/pt-br/accounts/welcome/",
    "/pt-br/accounts/profile/",
    "/pt-br/manage/profiles/",
]
VIEWS: list[tuple[Literal["light", "dark"], int]] = [("light", 1280), ("dark", 1280), ("light", 390)]
TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]


def _violations(page: Any) -> list[str]:
    page.add_script_tag(path=str(AXE))
    result = page.evaluate("tags => axe.run(document, {runOnly: {type: 'tag', values: tags}})", TAGS)
    return [
        f"{v['id']}: {node['target']} {node.get('failureSummary', '')[:160]}"
        for v in result["violations"]
        for node in v["nodes"]
    ]


@pytest.fixture
def server(django_db_setup: None, django_db_blocker: Any) -> Iterator[tuple[str, str]]:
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
        from apps.creators import services as creators
        from apps.creators.models import CreatorProfile

        profile = creators.ensure_personal_profile(user)
        creators.update_profile(
            profile,
            creators.ProfileChanges(
                "A11y Tester",
                "a11y_tester",
                bio="Testing",
                links=("https://example.com",),
                classification="solo",
            ),
            actor=user,
        )
        client = Client()
        client.force_login(user)
        thread = LiveServerThread("localhost", StaticFilesHandler, port=0)
        thread.daemon = True
        thread.start()
        thread.is_ready.wait()
        if thread.error:
            raise thread.error
        try:
            yield f"http://localhost:{thread.port}", client.cookies["sessionid"].value
        finally:
            thread.terminate()
            with transaction.atomic():
                with connection.cursor() as cursor:
                    cursor.execute("SET LOCAL vibegalaxy.audit_override = 'on'")
                Session.objects.all().delete()
                CreatorProfile.objects.filter(personal_user=user).delete()
                user.delete()
                with connection.cursor() as cursor:
                    cursor.execute("DELETE FROM audit_auditlog WHERE id > %s", [last_audit])


@pytest.mark.django_db
def test_runs_on_the_test_database() -> None:
    """Also makes pytest-django create the test database when only this file is run."""
    assert str(connection.settings_dict["NAME"]).startswith("test_")


def test_main_screens_have_no_axe_violations(server: tuple[str, str]) -> None:
    base_url, session = server

    problems: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for scheme, width in VIEWS:
            for signed_in, paths in ((False, PUBLIC), (True, SIGNED_IN)):
                context = browser.new_context(color_scheme=scheme, viewport={"width": width, "height": 900})
                if signed_in:
                    context.add_cookies([{"name": "sessionid", "value": session, "url": base_url}])
                page = context.new_page()
                for path in paths:
                    response = page.goto(base_url + path)
                    assert response is not None
                    assert response.status == 200, path
                    problems += [f"[{scheme} {width}px] {path} {v}" for v in _violations(page)]
                context.close()
        browser.close()
    assert not problems, "\n".join(problems)
