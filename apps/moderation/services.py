"""Public API of the `moderation` app.

Other apps must call only functions defined here (docs/04a-esquema-logico.md §1).

Generic moderation engine (E-F3.5): any app opens cases about its own objects (target type +
id) and registers a handler that applies a decision to them. Moderation never imports the
domain apps. Status flow (§4.3): open -> in_progress -> decided -> closed; `waiting` while the
requester must answer; an appeal is a new case pointing at the original (at most one).
"""

from __future__ import annotations

import re
import statistics
import unicodedata
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import datetime, timedelta

from django.core.cache import cache
from django.db import IntegrityError, transaction
from django.db.models import F, QuerySet
from django.utils import timezone
from django.utils.translation import gettext_lazy

from apps.audit import services as audit
from apps.core import flags
from apps.moderation.models import OPEN_STATUSES, BlockedEntry, ModerationCase, Report

Case = ModerationCase
Handler = Callable[[ModerationCase], None]
_HANDLERS: dict[str, Handler] = {}
_ROOM_LISTENERS: list[Callable[[], object]] = []

# Queue limit (RF-MOD-01, D-087): above it, new submissions wait outside, in order of arrival.
QUEUE_CAP = 200
QUEUE_LIMIT = flags.register(
    flags.Flag(
        "moderation.queue_limit",
        True,
        gettext_lazy("Limit of the review queue"),
        gettext_lazy("Above 200 cases, new creations wait outside the queue, in order of arrival."),
    )
)


@dataclass(frozen=True)
class Fact:
    label: str
    value: str
    url: str = ""


@dataclass(frozen=True)
class Check:
    label: str
    ok: bool


@dataclass(frozen=True)
class Presentation:
    """What the queue shows about a target. The owning app fills it in, so this app never
    imports the domain."""

    title: str
    subtitle: str = ""
    sender: str = ""
    url: str = ""
    facts: list[Fact] = field(default_factory=list)
    texts: list[Fact] = field(default_factory=list)
    checks: list[Check] = field(default_factory=list)
    confirm: str = ""  # something a person must verify before approving
    approve_label: str = ""  # what the main button does, when it is not "Approve"
    approve_reason: str = Case.Reason.MEETS_RULES
    reject_label: str = ""  # what "Refuse" does, when it is not refusing
    edit_url: str = ""  # where the team corrects the target before answering


Presenter = Callable[[ModerationCase], Presentation | None]
_PRESENTERS: dict[str, Presenter] = {}


def register_presenter(target_type: str, presenter: Presenter) -> None:
    _PRESENTERS[target_type] = presenter


def present(case: ModerationCase) -> Presentation:
    presenter = _PRESENTERS.get(case.target_type)
    found = presenter(case) if presenter is not None else None
    return found or Presentation(title=f"{case.target_type} #{case.target_id}")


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
    payload: dict[str, object] | None = None,
    deadline: timedelta | None = None,
) -> Report:
    """A person reports a problem, asks for a correction or a removal. Joins the open case."""
    if kind not in Report.Kind.values or reason not in Case.Reason.values:
        raise ModerationRefused("invalid")
    if reporter_id is None and not contact_email:
        raise ModerationRefused("no_contact")
    deadline = deadline or REPORT_DEADLINE.get(kind)
    case, _created = open_case(
        target_type,
        target_id,
        REPORT_CASE_KIND[kind],
        priority=priority,
        due_at=timezone.now() + deadline if deadline else None,
    )
    if reporter_id is not None and case.reports.filter(reporter_id=reporter_id).exists():
        raise ModerationRefused("already_reported")
    if reporter_id is None and case.reports.filter(contact_email__iexact=contact_email).exists():
        raise ModerationRefused("already_reported")
    return Report.objects.create(
        case=case,
        reporter_id=reporter_id,
        contact_email="" if reporter_id is not None else contact_email,
        kind=kind,
        reason=reason,
        text=text[:2000],
        payload=payload or {},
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
        _room_freed()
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
def withdraw(case_id: int, *, actor_id: int | None = None) -> bool:
    """The requester gave up before a decision: the case closes without one. False when it was
    already decided (someone in the team was faster)."""
    case = Case.objects.select_for_update().filter(pk=case_id, status__in=OPEN_STATUSES).first()
    if case is None:
        return False
    case.status = Case.Status.CLOSED
    case.save(update_fields=["status", "updated_at"])
    audit.record("moderation.withdrawn", target_type="moderation_case", target_id=case.pk, actor_id=actor_id)
    _room_freed()
    return True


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


# Kinds a person can decide on the queue page today; the others arrive with their features.
QUEUE_KINDS = (
    Case.Kind.PUBLICATION,
    Case.Kind.DISPUTE,
    Case.Kind.CORRECTION,
    Case.Kind.REMOVAL,
    Case.Kind.RECOMMENDATION,
    Case.Kind.MESSAGE,
)
REQUEST_KINDS = (Case.Kind.CORRECTION, Case.Kind.REMOVAL)


def root_of(case: ModerationCase) -> ModerationCase:
    """The case being contested, or the case itself."""
    return case.appeal_of or case


def is_request(case: ModerationCase) -> bool:
    """Someone asked for something about a live page, now or in the case being contested."""
    return root_of(case).kind in REQUEST_KINDS


def queue() -> QuerySet[ModerationCase]:
    """Everything waiting for a decision: most urgent first, then the nearest deadline, then oldest."""
    waiting = Case.objects.filter(status__in=OPEN_STATUSES, kind__in=QUEUE_KINDS)
    return waiting.order_by("priority", F("due_at").asc(nulls_last=True), "created_at")


def inbox(limit: int = 100) -> list[ModerationCase]:
    """Shared inbox (D-050): open cases, most urgent first, then oldest."""
    return list(Case.objects.filter(status=Case.Status.OPEN).order_by("priority", "created_at")[:limit])


def erase_old_contacts(days: int = 90) -> int:
    """Contact e-mails of people without an account are erased 90 days after the answer. A contest
    still open, or answered recently, keeps the address: there is an answer to receive."""
    finished = (Case.Status.DECIDED, Case.Status.CLOSED)
    cutoff = timezone.now() - timedelta(days=days)
    contested = Case.objects.filter(appeal_of__isnull=False).exclude(
        status__in=finished, updated_at__lt=cutoff
    )
    return (
        Report.objects.filter(case__status__in=finished, case__updated_at__lt=cutoff)
        .exclude(contact_email="")
        .exclude(case__in=contested.values("appeal_of"))
        .update(contact_email="")
    )


@transaction.atomic
def forget_reporter(user_id: int) -> None:
    """The account is being deleted: the cases stay, without the person and what they wrote. A
    request nobody else made has nothing left to answer, so it closes."""
    mine = Report.objects.filter(reporter_id=user_id)
    case_ids = set(mine.filter(case__kind__in=REQUEST_KINDS).values_list("case_id", flat=True))
    mine.update(reporter_id=None, text="", payload={})
    for case_id in sorted(case_ids):
        if not Report.objects.filter(case_id=case_id).exclude(text="").exists():
            withdraw(case_id)


def reports_by(user_id: int) -> QuerySet[Report]:
    return Report.objects.filter(reporter_id=user_id).select_related("case").order_by("pk")


# --- Queue limit (RF-MOD-01) ----------------------------------------------------------------------------


def has_room() -> bool:
    """False when the queue reached its limit (and the limit is on)."""
    return not flags.is_enabled(QUEUE_LIMIT.key) or queue().count() < QUEUE_CAP


def register_room_listener(listener: Callable[[], object]) -> None:
    """Called after a case leaves the queue, so an app can let waiting items in."""
    _ROOM_LISTENERS.append(listener)


def _room_freed() -> None:
    for listener in _ROOM_LISTENERS:
        transaction.on_commit(listener)


# --- Blocked words and sites (RF-MOD-02) ----------------------------------------------------------------

BLOCKED_CACHE = "vg:moderation:blocked"
VALUE_MAX = 100


def _plain(text: str) -> str:
    """Lowercase, without accents: "Crédito" and "credito" match."""
    folded = unicodedata.normalize("NFKD", text.casefold())
    return "".join(c for c in folded if not unicodedata.combining(c))


def clean_entry(kind: str, value: str) -> str:
    value = " ".join(value.split())
    if kind == BlockedEntry.Kind.SITE:
        value = re.sub(r"^[a-z]+://", "", value.lower()).split("/")[0].removeprefix("www.")
        if not re.fullmatch(r"[a-z0-9-]+(\.[a-z0-9-]+)+", value):
            raise ModerationRefused("invalid_site")
    elif kind == BlockedEntry.Kind.TERM:
        value = _plain(value)
        if len(value) < 3:
            raise ModerationRefused("too_short")
    else:
        raise ModerationRefused("invalid")
    if len(value) > VALUE_MAX:
        raise ModerationRefused("too_long")
    return value


@transaction.atomic
def add_blocked(kind: str, value: str, *, note: str = "", actor_id: int) -> BlockedEntry:
    value = clean_entry(kind, value)
    entry, created = BlockedEntry.objects.get_or_create(
        kind=kind, value=value, defaults={"note": note.strip()[:200], "created_by_id": actor_id}
    )
    if not created:
        raise ModerationRefused("already_listed")
    audit.record(
        "moderation.blocked_added",
        target_type="blocked_entry",
        target_id=entry.pk,
        actor_id=actor_id,
        data={"kind": kind, "value": value},
    )
    transaction.on_commit(lambda: cache.delete(BLOCKED_CACHE))
    return entry


@transaction.atomic
def remove_blocked(entry: BlockedEntry, *, actor_id: int) -> None:
    audit.record(
        "moderation.blocked_removed",
        target_type="blocked_entry",
        target_id=entry.pk,
        actor_id=actor_id,
        data={"kind": entry.kind, "value": entry.value},
    )
    entry.delete()
    transaction.on_commit(lambda: cache.delete(BLOCKED_CACHE))


def _blocked() -> list[tuple[str, str]]:
    found = cache.get(BLOCKED_CACHE)
    if found is None:
        found = list(BlockedEntry.objects.values_list("kind", "value"))
        cache.set(BLOCKED_CACHE, found, 60)
    return [(str(kind), str(value)) for kind, value in found]


def screen(texts: Iterable[str], hosts: Iterable[str]) -> list[str]:
    """The listed words found in the texts and the listed sites among the hosts."""
    text = _plain(" ".join(texts))
    names = {host.lower().removeprefix("www.") for host in hosts if host}

    def found(kind: str, value: str) -> bool:
        if kind == BlockedEntry.Kind.TERM:
            return re.search(rf"(?<!\w){re.escape(value)}(?!\w)", text) is not None
        return any(name == value or name.endswith(f".{value}") for name in names)

    return [value for kind, value in _blocked() if found(kind, value)]


# --- Numbers for the team (RF-MOD-07) -----------------------------------------------------------------


@dataclass(frozen=True)
class Numbers:
    waiting: int
    oldest_days: int | None
    median_hours: float | None  # from opening to decision, last 30 days
    requests_week: int


def numbers() -> Numbers:
    now = timezone.now()
    waiting = queue()
    oldest = waiting.order_by("created_at").values_list("created_at", flat=True).first()
    decided = Case.objects.filter(decided_at__gte=now - timedelta(days=30), kind__in=QUEUE_KINDS)
    spans = [
        (done - opened).total_seconds() / 3600
        for opened, done in decided.values_list("created_at", "decided_at")[:2000]
        if done is not None
    ]
    return Numbers(
        waiting=waiting.count(),
        oldest_days=(now - oldest).days if oldest else None,
        median_hours=round(statistics.median(spans), 1) if spans else None,
        requests_week=Report.objects.filter(created_at__gte=now - timedelta(days=7)).count(),
    )
