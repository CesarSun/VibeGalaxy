"""E-F3.5: feature flags and background tasks."""

from __future__ import annotations

import contextlib
from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager
from typing import Any

import pytest
from django.db import transaction
from django.http import Http404, HttpRequest, HttpResponse
from django.test import RequestFactory
from procrastinate.contrib.django import app
from procrastinate.testing import InMemoryConnector

from apps.core import flags
from apps.core.jobs import enqueue
from apps.core.models import FeatureFlag
from apps.core.tasks import ping

Capture = Callable[..., AbstractContextManager[list[Callable[[], Any]]]]


@pytest.fixture
def demo_flag() -> Iterator[flags.Flag]:
    flag = flags.register(flags.Flag(key="test_demo", default=True, label="Demo"))
    yield flag
    flags._REGISTRY.pop(flag.key, None)


@pytest.mark.django_db
def test_flag_uses_code_default_until_the_team_changes_it(demo_flag: flags.Flag) -> None:
    assert flags.is_enabled("test_demo") is True
    assert not flags.is_overridden("test_demo")
    previous = flags.set_enabled("test_demo", False, actor_id=7)
    assert previous is True
    assert flags.is_enabled("test_demo") is False
    assert FeatureFlag.objects.get(key="test_demo").updated_by_id == 7


@pytest.mark.django_db
def test_flag_read_is_cached(demo_flag: flags.Flag, django_assert_num_queries: Any) -> None:
    flags.is_enabled("test_demo")
    with django_assert_num_queries(0):
        assert flags.is_enabled("test_demo") is True


def test_unknown_flag_is_a_programming_error() -> None:
    with pytest.raises(KeyError):
        flags.is_enabled("nope")


@pytest.mark.django_db
def test_flag_switches_a_route_on_and_off(demo_flag: flags.Flag) -> None:
    @flags.flag_required("test_demo")
    def view(request: HttpRequest) -> HttpResponse:
        return HttpResponse("ok")

    request = RequestFactory().get("/")
    assert view(request).status_code == 200
    flags.set_enabled("test_demo", False, actor_id=None)
    with pytest.raises(Http404):
        view(request)


@pytest.mark.django_db
def test_eager_task_runs_after_commit_only(
    monkeypatch: pytest.MonkeyPatch, django_capture_on_commit_callbacks: Capture
) -> None:
    calls: list[str] = []
    monkeypatch.setattr("apps.core.tasks.logger.info", lambda *a, **k: calls.append("ran"))
    with django_capture_on_commit_callbacks(execute=True):
        enqueue(ping, note="x")
        assert calls == []  # not before the commit
    assert calls == ["ran"]

    calls.clear()
    with (
        django_capture_on_commit_callbacks(execute=True) as callbacks,
        contextlib.suppress(RuntimeError),
        transaction.atomic(),
    ):
        enqueue(ping, note="rolled back")
        raise RuntimeError
    assert callbacks == []
    assert calls == []


def test_queued_task_is_executed_by_a_worker(settings: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    settings.TASKS_EAGER = False
    # The worker also starts scheduled tasks that were due minutes ago: not here, whatever the time.
    monkeypatch.setattr(app.periodic_registry, "periodic_tasks", {})
    connector = InMemoryConnector()
    with app.replace_connector(connector):
        enqueue(ping, note="queue")
        assert [job["task_name"] for job in connector.jobs.values()] == ["core.ping"]
        app.run_worker(wait=False, install_signal_handlers=False, listen_notify=False, delete_jobs="never")
    assert [job["status"] for job in connector.jobs.values()] == ["succeeded"]


def test_periodic_cleanups_are_registered() -> None:
    names = {periodic.task.name for periodic in app.periodic_registry.periodic_tasks.values()}
    assert {"notifications.purge_sent", "moderation.erase_old_contacts", "catalog.refresh_sources"} <= names
