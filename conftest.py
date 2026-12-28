"""Test session setup: compiled translation catalogs (.mo, git-ignored) must exist before tests run."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent


def pytest_configure(config: pytest.Config) -> None:
    subprocess.run([sys.executable, str(ROOT / "scripts" / "i18n.py"), "compile"], cwd=ROOT, check=True)  # noqa: S603


@pytest.fixture(autouse=True)
def _clear_cache() -> None:
    """Cached values (feature flags, rate limits) must not leak from one test to the next."""
    from django.core.cache import cache

    cache.clear()


@pytest.fixture(autouse=True)
def _no_github_app(settings: object) -> None:
    """The owner's real GitHub App keys in .env must not change the tests; tests that need the App
    switch it on themselves (apps/catalog/tests/test_github_connect.py)."""
    settings.GITHUB_APP_SLUG = ""  # type: ignore[attr-defined]
    settings.GITHUB_APP_CLIENT_ID = ""  # type: ignore[attr-defined]
    settings.GITHUB_APP_CLIENT_SECRET = ""  # type: ignore[attr-defined]
