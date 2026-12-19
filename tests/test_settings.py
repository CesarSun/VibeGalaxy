"""Configuration is validated at startup (docs/08-operacao.md §2)."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _import_settings(**env: str) -> subprocess.CompletedProcess[str]:
    clean = {k: v for k, v in os.environ.items() if not k.startswith("DJANGO_")}
    return subprocess.run(
        [sys.executable, "-c", "import config.settings"],
        cwd=ROOT,
        env={**clean, **env},
        capture_output=True,
        text=True,
        check=False,
    )


def test_prod_requires_secret_key() -> None:
    result = _import_settings(DJANGO_ENV="prod", DJANGO_ALLOWED_HOSTS="example.org")
    assert result.returncode != 0
    assert "DJANGO_SECRET_KEY" in result.stderr


def test_prod_requires_allowed_hosts() -> None:
    result = _import_settings(DJANGO_ENV="prod", DJANGO_SECRET_KEY="x" * 50)
    assert result.returncode != 0
    assert "DJANGO_ALLOWED_HOSTS" in result.stderr


def test_unknown_env_is_rejected() -> None:
    result = _import_settings(DJANGO_ENV="staging")
    assert result.returncode != 0


def test_dev_boots_without_variables() -> None:
    assert _import_settings().returncode == 0


def test_prod_requires_mfa_dependency() -> None:
    import importlib.util

    if importlib.util.find_spec("fido2") is not None:
        return  # MFA installed: nothing to refuse
    result = _import_settings(
        DJANGO_ENV="prod", DJANGO_SECRET_KEY="x" * 50, DJANGO_ALLOWED_HOSTS="example.org", VG_DB_NAME="x"
    )
    assert result.returncode != 0
    assert "MFA is mandatory" in result.stderr
