"""E-F4.7 part 2 (D-091): Beta in numbers, exit criteria and the starting catalog."""

from __future__ import annotations

from datetime import timedelta

import pytest
from django.core.cache import cache
from django.test import Client
from django.utils import timezone

from apps.catalog.tests.test_publish import html_of, live
from apps.core import flags
from apps.creators.tests.test_profiles import account, client_for, named, url
from apps.discovery import beta
from apps.identity.models import Feedback, User

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def _fresh_cache() -> None:
    cache.clear()


@pytest.fixture
def judge() -> User:
    return account("mod@example.test", "moderator")


def _maker(email: str, n: int, judge: User, **over: object) -> None:
    user = account(email)
    named(user, f"Pessoa {n}", f"pessoa{n}")
    live(user, judge, f"https://m{n}.example/", name=f"Obra {n}", **over)


def test_examples_never_count(judge: User) -> None:
    _maker("real@example.test", 1, judge)
    _maker(f"exemplo@{beta.EXAMPLES_DOMAIN}", 2, judge)
    assert beta.real_creations().count() == 1
    assert not beta.real_people().filter(email__endswith=beta.EXAMPLES_DOMAIN).exists()
    money = next(row for row in beta.coverage() if row.key == "money")
    assert money.count == 1
    assert money.missing == beta.PER_CATEGORY - 1
    games = next(row for row in beta.coverage() if row.key == "games")
    assert games.count == 0


def test_criteria_follow_the_numbers(judge: User) -> None:
    for n in range(3):
        _maker(f"m{n}@example.test", n, judge)
    found = {str(c.label): c for c in beta.criteria()}
    assert found["Real creations live"].value == 3
    assert found["Real creations live"].percent == round(100 * 3 / beta.GOAL_CREATIONS)
    assert found[f"Categories with {beta.PER_CATEGORY} or more creations"].value == 1  # money
    assert found["Serious problems open"].done
    assert not found["Terms reviewed by a lawyer"].done
    flags.set_enabled(beta.TERMS_REVIEWED.key, True, actor_id=judge.pk)
    found = {str(c.label): c for c in beta.criteria()}
    assert found["Terms reviewed by a lawyer"].done


def test_returning_people_is_an_approximation() -> None:
    now = timezone.now()
    old = account("old@example.test")
    User.objects.filter(pk=old.pk).update(date_joined=now - timedelta(days=20), last_login=now)
    new = account("new@example.test")
    User.objects.filter(pk=new.pk).update(last_login=now)
    gone = account("gone@example.test")
    User.objects.filter(pk=gone.pk).update(
        date_joined=now - timedelta(days=40), last_login=now - timedelta(days=9)
    )
    assert beta.returning() == 1


def test_team_sees_the_page(judge: User) -> None:
    _maker("real@example.test", 1, judge)
    Feedback.objects.create(mood="great")
    assert Client().get(url("insights:beta")).status_code == 302
    assert client_for(account("nobody@example.test")).get(url("insights:beta")).status_code == 403
    html = html_of(client_for(account("cura@example.test", "curator")).get(url("insights:beta")))
    for text in ("Beta in numbers", "Criteria to leave the beta", "Starting catalog", "1/3", "😍 1"):
        assert text in html, text
    assert "Publish a community page" in html
