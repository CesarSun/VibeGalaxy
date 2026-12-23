"""The panel's "new password" button: local accounts only, and the same rules as the site."""

from __future__ import annotations

import io
from typing import Any

import pytest
from django.core.management import CommandError, call_command

from apps.identity.models import User

pytestmark = pytest.mark.django_db
NEW = "outra-senha-bem-longa-42"


def run(monkeypatch: pytest.MonkeyPatch, password: str, email: str = "ana@example.test") -> str:
    monkeypatch.setattr("sys.stdin", io.StringIO(password + "\n"))
    out = io.StringIO()
    call_command("vg_set_password", email, stdout=out)
    return out.getvalue()


def test_changes_the_password_without_showing_it(monkeypatch: pytest.MonkeyPatch, settings: Any) -> None:
    settings.ENV = "dev"
    user = User.objects.create_user(email="ana@example.test", password="not-a-secret-pass-1234")
    assert NEW not in run(monkeypatch, NEW, "ANA@example.test")
    user.refresh_from_db()
    assert user.check_password(NEW)
    for password, email in (("123", "ana@example.test"), (NEW, "nobody@example.test")):
        with pytest.raises(CommandError):
            run(monkeypatch, password, email)
    settings.ENV = "prod"
    with pytest.raises(CommandError):
        run(monkeypatch, "mais-uma-senha-longa-43")
    user.refresh_from_db()
    assert user.check_password(NEW)
