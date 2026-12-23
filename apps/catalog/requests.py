"""Corrections and removals (E-F4.2 part 2, RF-PUB-05, D-081 item 4).

Anyone, with or without an account, asks for a correction or for a page to be taken down. A
person in the team decides, with a reason; each decision can be contested once, by who asked
(when refused) or by who published (when removed). People follow the request through a signed
address, so nobody needs an account to read the answer.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import timedelta
from typing import Any

from django.core import signing
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import IntegrityError, transaction
from django.urls import reverse
from django.utils import timezone
from django.utils.crypto import salted_hmac
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy

from apps.audit import services as audit
from apps.catalog import needs, services
from apps.catalog.models import (
    DESCRIPTION_MAX,
    DESCRIPTION_MIN,
    NAME_MAX,
    TAGLINE_MAX,
    Product,
    ProductTranslation,
)
from apps.catalog.services import Mode, PublishRefused, Status
from apps.core import backoffice
from apps.identity.models import Level, User
from apps.moderation import services as moderation
from apps.moderation.models import OPEN_STATUSES, Report
from apps.notifications.services import send_email

Case = moderation.Case
Reason = Case.Reason
REQUESTS = (Report.Kind.CORRECTION, Report.Kind.REMOVAL_REQUEST)
TEXT_MIN, TEXT_MAX = 10, 2000
REQUESTS_PER_HOUR = 5
# Automatic quarantine (RF-MOD-03, D-087): a "dangerous link" warning from a trusted account, or
# from this many different people within the window, takes the page offline until the team looks.
QUARANTINE_PEOPLE = 3
QUARANTINE_WINDOW = timedelta(hours=24)
SALT = "catalog.request"


@dataclass(frozen=True)
class Topic:
    label: Any  # translated when shown
    help: Any
    kind: str
    reason: str
    priority: int
    days: int  # answer goal, best effort (docs/06-seguranca.md)


TOPICS: dict[str, Topic] = {
    "wrong": Topic(
        gettext_lazy("Wrong information"),
        gettext_lazy("Name, price, link, category or description."),
        Report.Kind.CORRECTION,
        Reason.INCOMPLETE,
        Case.Priority.OTHER,
        7,
    ),
    "link": Topic(
        gettext_lazy("Broken or dangerous link"),
        "",
        Report.Kind.CORRECTION,
        Reason.SCAM,
        Case.Priority.SECURITY,
        1,
    ),
    "creator": Topic(
        gettext_lazy("I made it and want it taken down"),
        gettext_lazy("Goes to the front of the line."),
        Report.Kind.REMOVAL_REQUEST,
        Reason.CREATOR_REQUEST,
        Case.Priority.RIGHTS,
        3,
    ),
    "unauthorized": Topic(
        gettext_lazy("It uses my work without permission"),
        gettext_lazy("Goes to the front of the line."),
        Report.Kind.REMOVAL_REQUEST,
        Reason.COPYRIGHT,
        Case.Priority.RIGHTS,
        3,
    ),
    "other": Topic(
        gettext_lazy("Another reason"),
        "",
        Report.Kind.CORRECTION,
        Reason.OTHER_RULE,
        Case.Priority.OTHER,
        7,
    ),
}


# Written on the case by `sources` when the project behind a live page changes.
SOURCE_NOTES = {
    "gone": gettext_lazy(
        "The project left GitHub or became private. Check that the main link still opens. The facts "
        "from GitHub no longer show on the page."
    ),
    "owner": gettext_lazy(
        "The project has another owner or address on GitHub. Check that the page still belongs to the "
        "same person."
    ),
}


# --- Asking ------------------------------------------------------------------------------------------


def _allow(who: str) -> bool:
    """A few requests per hour for each person or network. The address itself is not kept."""
    key = f"catalog:requests:{salted_hmac(SALT, who, algorithm='sha256').hexdigest()[:32]}"
    cache.add(key, 0, 3600)
    try:
        return cache.incr(key) <= REQUESTS_PER_HOUR
    except ValueError:  # expired between the two calls
        return True


def send(
    product: Product,
    topic: str,
    text: str,
    *,
    evidence: str = "",
    user: User | None = None,
    email: str = "",
    ip: str = "",
    language: str = "en",
) -> Report:
    chosen = TOPICS.get(topic)
    if chosen is None:
        raise PublishRefused("invalid", "topic")
    text = text.replace("\r\n", "\n").strip()
    if len(text) < TEXT_MIN:
        raise PublishRefused("note_short" if text else "required", "text")
    if len(text) > TEXT_MAX:
        raise PublishRefused("too_long", "text")
    proof = services.clean_link(evidence, "evidence").url if evidence.strip() else ""
    email = "" if user is not None else email.strip()
    if user is None:
        try:
            validate_email(email)
        except ValidationError as error:
            raise PublishRefused("invalid_email" if email else "required", "email") from error
        if len(email) > 254:
            raise PublishRefused("invalid_email", "email")
    if not services.public().filter(pk=product.pk).exists():
        raise PublishRefused("not_public")
    if not _allow(f"user:{user.pk}" if user is not None else f"ip:{ip}"):
        raise PublishRefused("too_many_requests")
    try:
        with transaction.atomic():
            report = moderation.add_report(
                services.TARGET,
                product.pk,
                chosen.kind,
                chosen.reason,
                text=text,
                reporter_id=user.pk if user is not None else None,
                contact_email=email,
                priority=chosen.priority,
                payload={"topic": topic, "evidence": proof, "language": language},
                deadline=timedelta(days=chosen.days),
            )
            audit.record(
                "product.request_sent",
                target_type=services.TARGET,
                target_id=product.pk,
                actor_id=user.pk if user is not None else None,
                data={"topic": topic, "case_id": report.case_id},
            )
            if topic == "link":
                _maybe_quarantine(product, report, user)
    except (moderation.ModerationRefused, IntegrityError) as error:
        raise PublishRefused("already_asked") from error
    return report


def _trusted(user: User | None) -> bool:
    return user is not None and (user.level == Level.TRUSTED or backoffice.can(user, "moderate"))


def _maybe_quarantine(product: Product, report: Report, user: User | None) -> None:
    case = report.case
    if case.checks.get("quarantine"):
        return
    recent = case.reports.filter(created_at__gte=timezone.now() - QUARANTINE_WINDOW, payload__topic="link")
    people = {
        f"user:{who}" if who is not None else f"mail:{mail.lower()}"
        for who, mail in recent.values_list("reporter_id", "contact_email")
    }
    if not _trusted(user) and len(people) < QUARANTINE_PEOPLE:
        return
    fresh = Product.objects.select_for_update().filter(pk=product.pk, status=Status.PUBLISHED).first()
    if fresh is None:
        return
    fresh.status = Status.HIDDEN
    fresh.save(update_fields=["status", "updated_at"])
    moderation.open_case(case.target_type, case.target_id, case.kind, checks={"quarantine": True})
    audit.record(
        "product.quarantined",
        target_type=services.TARGET,
        target_id=fresh.pk,
        data={"case_id": case.pk, "people": len(people)},
    )
    _tell_author(fresh, "catalog/quarantined", {"product_id": fresh.pk, "case_id": case.pk})


# --- Following the answer ------------------------------------------------------------------------------


def token_of(report: Report) -> str:
    return signing.dumps(report.pk, salt=SALT)


def by_token(token: str) -> Report | None:
    try:
        pk = signing.loads(token, salt=SALT)
    except signing.BadSignature:
        return None
    reports = Report.objects.select_related("case").filter(case__target_type=services.TARGET)
    return reports.filter(pk=pk, kind__in=REQUESTS).first()


@dataclass(frozen=True)
class Answer:
    """`state`: waiting, accepted, refused (may be contested), contested, final or closed."""

    state: str
    case: moderation.Case | None = None  # the decision to show


def answer(report: Report) -> Answer:
    case = report.case
    if case.status in OPEN_STATUSES:
        return Answer("waiting")
    if not case.decision:
        return Answer("closed")
    appeal = Case.objects.filter(appeal_of=case).first()
    decided = appeal if appeal is not None and appeal.decision else None
    if case.decision == Case.Decision.APPROVE:
        if decided is not None and decided.decision == Case.Decision.APPROVE:
            return Answer("final", decided)  # who published contested, and the page came back
        return Answer("accepted", case)
    if appeal is None:
        return Answer("refused", case)
    if appeal.status in OPEN_STATUSES:
        return Answer("contested", case)
    if decided is not None and decided.decision == Case.Decision.APPROVE:
        return Answer("accepted", decided)
    return Answer("final", decided or case)


def contest(report: Report, text: str) -> None:
    text = text.replace("\r\n", "\n").strip()
    if not text:
        raise PublishRefused("required", "text")
    if answer(report).state != "refused":
        raise PublishRefused("nothing_to_contest")
    try:
        moderation.appeal(report.case, reporter_id=report.reporter_id, text=text[:TEXT_MAX])
    except moderation.ModerationRefused as error:  # someone else contested the same decision first
        raise PublishRefused("nothing_to_contest") from error


# --- The team corrects the page --------------------------------------------------------------------------


@dataclass(frozen=True)
class Fix:
    name: str
    tagline: str
    description: str
    price_model: str
    link: str
    needs: tuple[str, ...] | None = None  # None = leave as it is
    need_other: str = ""


@transaction.atomic
def fix(product: Product, changes: Fix, *, actor: User) -> list[str]:
    """Correct a live page. Returns the names of what changed. On an official page the main link is
    part of the proof, so only its creator may change it."""
    found = Product.objects.select_for_update().filter(pk=product.pk, status=Status.PUBLISHED).first()
    if found is None:
        raise PublishRefused("not_public")
    if not actor.is_superuser and services.is_own(actor, found):
        raise PublishRefused("own_item")
    text = services.original(found)
    before = [found.name, text.tagline, text.description, found.price_model, found.official_url]
    found.name = services.clean_line(changes.name, NAME_MAX, "name")
    text.tagline = services.clean_line(changes.tagline, TAGLINE_MAX, "tagline")
    text.description = changes.description.replace("\r\n", "\n").strip()
    if not found.name or not text.tagline:
        raise PublishRefused("required", "tagline" if found.name else "name")
    if len(text.description) > DESCRIPTION_MAX:
        raise PublishRefused("too_long", "description")
    if len(text.description) < DESCRIPTION_MIN:
        raise PublishRefused("too_short", "description")
    if changes.price_model not in Product.Price.values:
        raise PublishRefused("invalid", "price_model")
    found.price_model = changes.price_model
    helped, helps = needs.answers(found), None
    before.append("|".join((*helped, found.need_other)))
    if changes.needs is not None:
        helps, found.need_other = services.clean_needs(found, found.format, changes.needs, changes.need_other)
        if not helps and not found.need_other:
            raise PublishRefused("required", "needs")
    if found.publication_mode == Mode.COMMUNITY:
        services.move_link(found, services.clean_link(changes.link, "link"))
    try:
        with transaction.atomic():
            found.save()
    except IntegrityError as error:  # the same link went live at this very moment
        raise PublishRefused("duplicate", "link") from error
    if helps is not None:
        needs.store(found, helps)
    ProductTranslation.objects.filter(pk=text.pk).update(
        tagline=text.tagline, description=text.description, updated_at=timezone.now()
    )
    after = [found.name, text.tagline, text.description, found.price_model, found.official_url]
    after.append("|".join((*needs.answers(found), found.need_other)))
    names = ("name", "tagline", "description", "price_model", "link", "needs")
    changed = [name for name, old, new in zip(names, before, after, strict=True) if old != new]
    if changed:
        audit.record(
            "product.fixed",
            target_type=services.TARGET,
            target_id=found.pk,
            actor_id=actor.pk,
            data={"changed": changed},
        )
        _tell_author(found, "catalog/corrected", {"product_id": found.pk})
    return changed


# --- The decision -------------------------------------------------------------------------------------------


def _by_author(case: moderation.Case) -> bool:
    """The contest came from who published the page, against its removal."""
    root = case.appeal_of
    return root is not None and root.decision == Case.Decision.APPROVE


def _tell_author(product: Product, template: str, context: dict[str, Any]) -> None:
    author = product.submitted_by
    if author is not None and author.is_active:
        send_email(template, author.email, author.ui_language, context, user_id=author.pk)


def _tell_requesters(root: moderation.Case) -> None:
    for report in root.reports.filter(kind__in=REQUESTS):
        user = User.objects.filter(pk=report.reporter_id or 0, is_active=True).first()
        address = user.email if user is not None else report.contact_email
        if address:
            send_email(
                "catalog/request_answer",
                address,
                user.ui_language if user is not None else str(report.payload.get("language", "en")),
                {"report_id": report.pk},
                user_id=user.pk if user is not None else None,
            )


def _apply(case: moderation.Case) -> None:
    """Moderation handler; runs inside the decision's transaction."""
    if not moderation.is_request(case):
        services.apply_publication(case)
        return
    refused = moderation.ModerationRefused
    root = moderation.root_of(case)
    product = Product.objects.select_for_update().filter(pk=case.target_id).first()
    if product is None:
        raise refused("changed")
    if case.decision not in (Case.Decision.APPROVE, Case.Decision.REJECT):
        raise refused("invalid")
    judge = services.check_judge(product, case)
    if not judge.is_superuser and root.reports.filter(reporter_id=judge.pk).exists():
        raise refused("own_item")
    accepted, by_author = case.decision == Case.Decision.APPROVE, _by_author(case)
    context = {"product_id": product.pk, "case_id": case.pk}
    if accepted and by_author:
        _put_back(product, case)
        _tell_author(product, "catalog/published", context)
    elif by_author:
        _tell_author(product, "catalog/removed", context)
        return  # a removal that stands is no news for who asked for it
    elif accepted and root.kind == Case.Kind.REMOVAL:
        if product.status in (Status.PUBLISHED, Status.HIDDEN):
            _set_status(product, Status.REMOVED, "product.removed", case)
            _tell_author(product, "catalog/removed", context)
        elif product.status != Status.REMOVED:
            raise refused("changed")
    elif root.checks.get("quarantine") and product.status == Status.HIDDEN:
        # Paused by warnings: dangerous after all, it leaves; otherwise it comes back.
        if accepted:
            _set_status(product, Status.REMOVED, "product.removed", case)
            _tell_author(product, "catalog/removed", context)
        else:
            _set_status(product, Status.PUBLISHED, "product.restored", case)
            _tell_author(product, "catalog/back_online", context)
    _tell_requesters(root)


def _put_back(product: Product, case: moderation.Case) -> None:
    refused = moderation.ModerationRefused
    if product.status != Status.REMOVED:
        raise refused("changed")
    link, source_id = product.official_url_normalized, product.source_id
    if services.live_with(link, besides=product, source_id=source_id) is not None:
        raise refused("duplicate")
    _set_status(product, Status.PUBLISHED, "product.restored", case)


def _set_status(product: Product, status: str, action: str, case: moderation.Case) -> None:
    product.status = status
    product.save(update_fields=["status", "updated_at"])
    audit.record(
        action,
        target_type=services.TARGET,
        target_id=product.pk,
        actor_id=case.decided_by_id,
        data={"case_id": case.pk},
    )


def topic_label(report: Report) -> str:
    topic = TOPICS.get(str(report.payload.get("topic", "")))
    return str(topic.label) if topic is not None else report.get_reason_display()


def _present(case: moderation.Case) -> moderation.Presentation | None:
    """What the moderation queue shows: the request first, then the creation."""
    base = services.present_product(case)
    if base is None or not moderation.is_request(case):
        return base
    fact, root = moderation.Fact, moderation.root_of(case)
    facts, texts = [], []
    asked = list(root.reports.order_by("pk"))
    if found := SOURCE_NOTES.get(str(root.checks.get("source", ""))):
        facts.append(fact(_("Request"), _("Automatic check of GitHub")))
        texts.append(fact(_("What changed"), str(found)))
    for report in asked:
        facts.append(fact(_("Request"), topic_label(report)))
        who = f"#{report.reporter_id}" if report.reporter_id else report.contact_email
        facts.append(fact(_("Asked by"), who or "—"))
        if evidence := str(report.payload.get("evidence", "")):
            facts.append(fact(_("Link that helps to check"), evidence, evidence))
        if root.pk != case.pk and report.text:
            texts.append(fact(_("The request"), report.text))
    if root.pk != case.pk:
        first = f"{root.get_decision_display()}: {root.get_decision_reason_display()}. {root.decision_note}"
        texts.append(fact(_("First decision"), first.strip()))
    if _by_author(case):
        label, reason, confirm = _("Put the page back"), str(Reason.MEETS_RULES), ""
    elif root.kind == Case.Kind.REMOVAL:
        label = _("Take the page down")
        reason = asked[0].reason if asked else str(Reason.OTHER_RULE)
        confirm = _("I checked the request and this page must leave VibeGalaxy.")
    elif root.checks.get("quarantine"):
        facts.insert(
            0, fact(_("Situation"), _("Offline since the warnings. Refusing the request puts it back."))
        )
        label, reason = _("Take the page down"), str(Reason.SCAM)
        confirm = _("I opened the link carefully and it is dangerous.")
    else:
        label, reason, confirm = _("Mark as corrected"), str(Reason.INCOMPLETE), ""
    fixable = root.kind == Case.Kind.CORRECTION and services.public().filter(pk=case.target_id).exists()
    return replace(
        base,
        facts=[*facts, *base.facts],
        texts=[*texts, *base.texts],
        confirm=confirm,
        approve_label=label,
        approve_reason=reason,
        edit_url=f"{reverse('catalog:fix', args=[case.target_id])}?case={case.pk}" if fixable else "",
    )


# --- Account lifecycle ---------------------------------------------------------------------------


def forget(user_id: int) -> None:
    moderation.forget_reporter(user_id)


def export(user: User) -> dict[str, Any]:
    reports = moderation.reports_by(user.pk).filter(case__target_type=services.TARGET)
    return {
        "creation_requests": [
            {
                "creation_id": report.case.target_id,
                "kind": report.kind,
                "topic": report.payload.get("topic", ""),
                "text": report.text,
                "link": report.payload.get("evidence", ""),
                "sent_at": report.created_at.isoformat(),
            }
            for report in reports
        ]
    }


def install() -> None:
    """Called once from AppConfig.ready: every decision about a creation comes through here."""
    moderation.register_handler(services.TARGET, _apply)
    moderation.register_presenter(services.TARGET, _present)
