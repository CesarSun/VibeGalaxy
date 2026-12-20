"""E-F3.5: generic moderation engine (docs/04a-esquema-logico.md §3.10, §4.3)."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import timedelta

import pytest
from django.utils import timezone

from apps.audit.models import AuditLog
from apps.moderation import services
from apps.moderation.models import ModerationCase, Report

pytestmark = pytest.mark.django_db
Case = ModerationCase


@pytest.fixture
def applied() -> Iterator[list[tuple[int, str]]]:
    calls: list[tuple[int, str]] = []
    services.register_handler("demo_item", lambda case: calls.append((case.target_id, case.decision)))
    yield calls
    services._HANDLERS.pop("demo_item", None)


def test_generic_case_is_opened_and_decided(applied: list[tuple[int, str]]) -> None:
    case, created = services.open_case("demo_item", 5, "publication", checks={"https": True})
    assert created
    case = services.take(case, actor_id=1)
    assert (case.status, case.assigned_to_id) == ("in_progress", 1)
    case = services.decide(case, "approve", "meets_rules", actor_id=1, note="ok")
    assert case.status == "decided"
    assert case.decided_by_id == 1
    assert applied == [(5, "approve")]  # the owning app applied it
    case = services.close(case, actor_id=1)
    assert case.status == "closed"
    actions = list(AuditLog.objects.filter(target_id=str(case.pk)).values_list("action", flat=True))
    assert actions == ["moderation.opened", "moderation.taken", "moderation.decided", "moderation.closed"]


def test_failing_handler_cancels_the_decision() -> None:
    def broken(case: ModerationCase) -> None:
        raise RuntimeError("could not hide")

    services.register_handler("fragile", broken)
    try:
        case, _ = services.open_case("fragile", 1, "report")
        with pytest.raises(RuntimeError):
            services.decide(case, "hide", "spam", actor_id=1)
        case.refresh_from_db()
        assert (case.status, case.decision) == ("open", "")
    finally:
        services._HANDLERS.pop("fragile", None)


def test_reports_on_the_same_target_join_one_case_and_raise_priority() -> None:
    first = services.add_report("demo_item", 9, "report", "spam", reporter_id=1)
    second = services.add_report(
        "demo_item", 9, "report", "scam", reporter_id=2, priority=Case.Priority.SECURITY
    )
    assert first.case_id == second.case_id
    case = Case.objects.get(pk=first.case_id)
    assert case.priority == Case.Priority.SECURITY
    assert case.reports.count() == 2
    with pytest.raises(services.ModerationRefused, match="already_reported"):
        services.add_report("demo_item", 9, "report", "spam", reporter_id=1)


def test_removal_request_without_account_needs_contact_and_gets_a_deadline() -> None:
    with pytest.raises(services.ModerationRefused, match="no_contact"):
        services.add_report("demo_item", 3, "removal_request", "copyright")
    report = services.add_report(
        "demo_item", 3, "removal_request", "copyright", contact_email="x@example.com"
    )
    assert report.case.kind == "removal"
    assert report.case.due_at is not None
    assert report.case.due_at - timezone.now() > timedelta(days=6)


def test_new_case_after_the_previous_one_closed() -> None:
    case, _ = services.open_case("demo_item", 4, "report")
    services.decide(case, "reject", "meets_rules", actor_id=1)
    again, created = services.open_case("demo_item", 4, "report")
    assert created
    assert again.pk != case.pk


def test_invalid_transitions_are_refused() -> None:
    case, _ = services.open_case("demo_item", 6, "report")
    with pytest.raises(services.ModerationRefused):
        services.close(case)  # must be decided first
    services.decide(case, "hide", "spam", actor_id=1)
    with pytest.raises(services.ModerationRefused):
        services.decide(case, "remove", "spam", actor_id=1)
    with pytest.raises(services.ModerationRefused, match="invalid"):
        services.open_case("demo_item", 6, "whatever")


def test_appeal_is_a_new_case_and_only_once() -> None:
    case, _ = services.open_case("demo_item", 8, "report")
    with pytest.raises(services.ModerationRefused, match="not_decided"):
        services.appeal(case)
    services.decide(case, "remove", "copyright", actor_id=1)
    appeal = services.appeal(case, reporter_id=5, text="It is mine")
    assert (appeal.kind, appeal.appeal_of_id) == ("dispute", case.pk)
    with pytest.raises(services.ModerationRefused, match="already_appealed"):
        services.appeal(case)


def test_inbox_shows_most_urgent_then_oldest() -> None:
    low, _ = services.open_case("demo_item", 1, "report", priority=Case.Priority.OTHER)
    urgent, _ = services.open_case("demo_item", 2, "report", priority=Case.Priority.SECURITY)
    taken, _ = services.open_case("demo_item", 3, "report")
    services.take(taken, actor_id=1)
    assert [c.pk for c in services.inbox()] == [urgent.pk, low.pk]


def test_contact_emails_are_erased_90_days_after_closing() -> None:
    report = services.add_report("demo_item", 11, "correction", "incomplete", contact_email="x@example.com")
    case = report.case
    services.decide(case, "approve", "meets_rules", actor_id=1)
    services.close(case)
    Case.objects.filter(pk=case.pk).update(updated_at=timezone.now() - timedelta(days=91))
    assert services.erase_old_contacts() == 1
    assert Report.objects.get(pk=report.pk).contact_email == ""
