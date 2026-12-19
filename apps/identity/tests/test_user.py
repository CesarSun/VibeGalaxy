from __future__ import annotations

import pytest
from django.db import IntegrityError

from apps.identity.models import User


@pytest.mark.django_db
def test_email_is_login_and_lowercased() -> None:
    user = User.objects.create_user("Pessoa@Example.org")
    assert user.email == "pessoa@example.org"
    assert not user.has_usable_password()


@pytest.mark.django_db
def test_email_is_unique_ignoring_case() -> None:
    User.objects.create_user("a@example.org")
    with pytest.raises(IntegrityError):
        User.objects.create(email="A@example.org")


@pytest.mark.django_db
def test_str_does_not_leak_email() -> None:
    user = User.objects.create_user("private@example.org")
    assert "private" not in str(user)
