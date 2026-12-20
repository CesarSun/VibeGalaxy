"""Public API of the `moderation` app.

Other apps must call only functions defined here (docs/04a-esquema-logico.md §1).

Generic moderation engine (E-F3.5): any app opens cases about its own objects (target type +
id) and registers a handler that applies a decision to them. Moderation never imports the
domain apps. Status flow (§4.3): open -> in_progress -> decided -> closed; `waiting` while the
requester must answer; an appeal is a new case pointing at the original (at most one).
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timedelta

from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.audit import services as audit
from apps.moderation.models import OPEN_STATUSES, ModerationCase, Report

Case = ModerationCase
Handler = Callable[[ModerationCase], None]
_HANDLERS: dict[str, Handler] = {}

TRANSITIONS: dict[str, set[str]] = {
    Case.Status.OPEN: {Case.Status.IN_PROGRESS, Case.Status.WAITING, Case.Status.DECIDED},
    Case.Status.IN_PROGRESS: {Case.Status.OPEN, Case.Status.WAITING, Case.Status.DECIDED},
    Case.Status.WAITING: {Case.Status.OPEN, Case.Status.IN_PROGRESS, Case.Status.DECIDED},
    Case.Status.DECIDED: {Case.Status.CLOSED},
    Case.Status.CLOSED: set(),
}


class ModerationRefused(Exception):
    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def register_handler(target_type: str, handler: Handler) -> None:
    """The app owning `target_type` applies decisions to its objects (e.g. hides a product).
    Runs inside the decision's transaction: if it fails, the decision is not saved."""
    _HANDLERS[target_type] = handler


def _move(case: ModerationCase, status: str) -> None:
    if status not in TRANSITIONS[case.status]:
        raise ModerationRefused("invalid_transition")
    case.status = status


@transaction.atomic
def open_case(
    target_type: str,
    target_id: int,
    kind: str,
    *,
    priority: int = Case.Priority.OTHER,
    checks: dict[str, object] | None = None,
    due_at: datetime | None = None,
) -> tuple[ModerationCase, bool]:
    """Open a case, or return the one already open for the same target and kind (grouping).
    A more urgent priority or an earlier deadline from the new request is kept."""
    if kind not in Case.Kind.values or priority not in Case.Priority.values:
        raise ModerationRefused("invalid")
    for _attempt in range(2):
        existing = (
            Case.objects.select_for_update()
            .filter(target_type=target_type, target_id=target_id, kind=kind, status__in=OPEN_STATUSES)
            .first()
        )
        if existing is not None:
            changed = []
            if priority < existing.priority:
                existing.priority = priority
                changed.append("priority")
            if due_at and (existing.due_at is None or due_at < existing.due_at):
                existing.due_at = due_at
                changed.append("due_at")
            if checks:
                existing.checks = {**existing.checks, **checks}
                changed.append("checks")
            if changed:
                existing.save(update_fields=[*changed, "updated_at"])
            return existing, False
        try:
            with transaction.atomic():
                case = Case.objects.create(
                    target_type=target_type,
                    target_id=target_id,
                    kind=kind,
                    priority=priority,
                    checks=checks or {},
                    due_at=due_at,
                )
        except IntegrityError:
            continue  # someone opened it at the same time: join theirs
        audit.record(
            "moderation.opened", target_type="moderation_case", target_id=case.pk, data={"kind": kind}
        )
        return case, True
    raise ModerationRefused("conflict")


REPORT_CASE_KIND: dict[str, str] = {
    Report.Kind.REPORT: Case.Kind.REPORT,
    Report.Kind.CORRECTION: Case.Kind.CORRECTION,
    Report.Kind.REMOVAL_REQUEST: Case.Kind.REMOVAL,
}
REPORT_DEADLINE: dict[str, timedelta] = {
    Report.Kind.REMOVAL_REQUEST: timedelta(days=7),
    Report.Kind.CORRECTION: timedelta(days=14),
}


@transaction.atomic
def add_report(
    target_type: str,
    target_id: int,
    kind: str,
    reason: str,
    *,
    text: str = "",
    reporter_id: int | None = None,
    contact_email: str = "",
    weight: float = 1.0,
    priority: int = Case.Priority.OTHER,
) -> Report:
    """A person reports a problem, asks for a correction or a removal. Joins the open case."""
    if kind not in Report.Kind.values or reason not in Case.Reason.values:
        raise ModerationRefused("invalid")
    if reporter_id is None and not contact_email:
        raise ModerationRefused("no_contact")
    deadline = REPORT_DEADLINE.get(kind)
    case, _created = open_case(
        target_type,
        target_id,
        REPORT_CASE_KIND[kind],
        priority=priority,
        due_at=timezone.now() + deadline if deadline else None,
    )
    if reporter_id is not None and case.reports.filter(reporter_id=reporter_id).exists():
        raise ModerationRefused("already_reported")
    return Report.objects.create(
        case=case,
        reporter_id=reporter_id,
        contact_email="" if reporter_id is not None else contact_email,
        kind=kind,
        reason=reason,
        text=text[:2000],
        reporter_weight=weight,
    )


def _locked(case: ModerationCase) -> ModerationCase:
    return Case.objects.select_for_update().get(pk=case.pk)


@transaction.atomic
def take(case: ModerationCase, *, actor_id: int) -> ModerationCase:
    """A moderator starts working on the case (it leaves the shared inbox)."""
    case = _locked(case)
    _move(case, Case.Status.IN_PROGRESS)
    case.assigned_to_id = actor_id
    case.save(update_fields=["status", "assigned_to_id", "updated_at"])
    audit.record("moderation.taken", target_type="moderation_case", target_id=case.pk, actor_id=actor_id)
    return case


@transaction.atomic
def wait_for_requester(case: ModerationCase, *, actor_id: int) -> ModerationCase:
    case = _locked(case)
    _move(case, Case.Status.WAITING)
    case.save(update_fields=["status", "updated_at"])
    audit.record("moderation.waiting", target_type="moderation_case", target_id=case.pk, actor_id=actor_id)
    return case


def decide(
    case: ModerationCase, decision: str, reason: str, *, actor_id: int, note: str = ""
) -> ModerationCase:
    """Record the decision and let the owning app apply it, all in one transaction."""
    if decision not in Case.Decision.values or reason not in Case.Reason.values:
        raise ModerationRefused("invalid")
    with transaction.atomic():
        case = _locked(case)
        _move(case, Case.Status.DECIDED)
        case.decision = decision
        case.decision_reason = reason
        case.decision_note = note[:2000]
        case.decided_by_id = actor_id
        case.decided_at = timezone.now()
        case.save()
        handler = _HANDLERS.get(case.target_type)
        if handler is not None:
            handler(case)
        audit.record(
            "moderation.decided",
            target_type="moderation_case",
            target_id=case.pk,
            data={
                "decision": decision,
                "reason": reason,
                "target_type": case.target_type,
                "target_id": case.target_id,
            },
            actor_id=actor_id,
        )
    return case


@transaction.atomic
def close(case: ModerationCase, *, actor_id: int | None = None) -> ModerationCase:
    case = _locked(case)
    _move(case, Case.Status.CLOSED)
    case.save(update_fields=["status", "updated_at"])
    audit.record("moderation.closed", target_type="moderation_case", target_id=case.pk, actor_id=actor_id)
    return case


@transaction.atomic
def appeal(case: ModerationCase, *, reporter_id: int | None = None, text: str = "") -> ModerationCase:
    """Contest a decision: a new case pointing at the original. Only once per case."""
    case = _locked(case)
    if case.status not in (Case.Status.DECIDED, Case.Status.CLOSED):
        raise ModerationRefused("not_decided")
    if case.appeal_of_id is not None or Case.objects.filter(appeal_of=case).exists():
        raise ModerationRefused("already_appealed")
    new = Case.objects.create(
        target_type=case.target_type,
        target_id=case.target_id,
        kind=Case.Kind.DISPUTE,
        priority=case.priority,
        appeal_of=case,
        checks={"appeal_text_length": len(text)},
    )
    if text or reporter_id is not None:
        Report.objects.create(
            case=new,
            reporter_id=reporter_id,
            kind=Report.Kind.REPORT,
            reason=case.decision_reason or Case.Reason.OTHER_RULE,
            text=text[:2000],
        )
    audit.record(
        "moderation.appealed", target_type="moderation_case", target_id=new.pk, data={"appeal_of": case.pk}
    )
    return new


def inbox(limit: int = 100) -> list[ModerationCase]:
    """Shared inbox (D-050): open cases, most urgent first, then oldest."""
    return list(Case.objects.filter(status=Case.Status.OPEN).order_by("priority", "created_at")[:limit])


def erase_old_contacts(days: int = 90) -> int:
    """Contact e-mails of people without an account are erased 90 days after the case closes."""
    cutoff = timezone.now() - timedelta(days=days)
    return (
        Report.objects.filter(case__status=Case.Status.CLOSED, case__updated_at__lt=cutoff)
        .exclude(contact_email="")
        .update(contact_email="")
    )
