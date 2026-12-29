"""E-F3.5: product e-mails go through the outbox and the queue, rendered in the right language."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager
from datetime import timedelta
from typing import Any

import pytest
from django.core import mail
from django.utils import timezone

from apps.notifications import services
from apps.notifications.models import EmailOutbox

Capture = Callable[..., AbstractContextManager[list[Callable[[], Any]]]]
pytestmark = pytest.mark.django_db


@pytest.fixture
def gone_template() -> Iterator[str]:
    def builder(context: dict[str, Any]) -> dict[str, Any]:
        raise services.EmailNotSendable

    services.register_email("notifications/gone", builder)
    yield "notifications/gone"
    services._BUILDERS.pop("notifications/gone", None)


@pytest.mark.parametrize(("language", "greeting"), [("en", "Hello!"), ("pt-br", "Olá!"), ("es", "¡Hola!")])
def test_test_email_is_sent_in_each_language(
    language: str, greeting: str, django_capture_on_commit_callbacks: Capture
) -> None:
    with django_capture_on_commit_callbacks(execute=True):
        row = services.send_email("notifications/test", "a@example.com", language)
    row.refresh_from_db()
    assert row.status == "sent"
    assert row.attempts == 1
    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == ["a@example.com"]
    assert greeting in str(mail.outbox[0].body)


def test_outbox_keeps_only_ids_and_is_sent_once(django_capture_on_commit_callbacks: Capture) -> None:
    with django_capture_on_commit_callbacks(execute=True):
        row = services.send_email("notifications/test", "a@example.com", "en", {"thing_id": 3})
    assert row.context == {"thing_id": 3}
    assert services.deliver_now(row.pk) == "sent"  # second delivery is a no-op
    assert len(mail.outbox) == 1


def test_unknown_language_falls_back_and_unregistered_template_fails() -> None:
    row = services.send_email("notifications/test", "a@example.com", "xx")
    assert row.language == "en"
    with pytest.raises(KeyError):
        services.send_email("notifications/nope", "a@example.com", "en")


def test_message_that_no_longer_makes_sense_is_not_sent(
    gone_template: str, django_capture_on_commit_callbacks: Capture
) -> None:
    with django_capture_on_commit_callbacks(execute=True):
        row = services.send_email(gone_template, "a@example.com", "en")
    row.refresh_from_db()
    assert row.status == "failed"
    assert mail.outbox == []


def test_transport_error_keeps_the_row_queued_for_retry(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    row = services.send_email("notifications/test", "a@example.com", "en")
    monkeypatch.setattr(
        "django.core.mail.EmailMultiAlternatives.send",
        lambda self: (_ for _ in ()).throw(ConnectionRefusedError("smtp down")),
    )
    with pytest.raises(ConnectionRefusedError, match="smtp down"):
        services.deliver_now(row.pk)
    row.refresh_from_db()
    assert (row.status, row.attempts) == ("queued", 1)


def test_sent_rows_are_purged_after_90_days() -> None:
    old = EmailOutbox.objects.create(
        to_address="a@example.com",
        template="notifications/test",
        language="en",
        status="sent",
        sent_at=timezone.now() - timedelta(days=91),
    )
    recent = EmailOutbox.objects.create(
        to_address="b@example.com",
        template="notifications/test",
        language="en",
        status="sent",
        sent_at=timezone.now(),
    )
    assert services.purge_sent() == 1
    assert not EmailOutbox.objects.filter(pk=old.pk).exists()
    assert EmailOutbox.objects.filter(pk=recent.pk).exists()


def test_reserved_addresses_never_receive(django_capture_on_commit_callbacks: Capture) -> None:
    """Team and example accounts use the reserved ".invalid" domain: nothing goes out."""
    with django_capture_on_commit_callbacks(execute=True):
        row = services.send_email("notifications/test", "curadoria@vibegalaxy.invalid", "en")
    assert row.status == "failed"
    assert mail.outbox == []
