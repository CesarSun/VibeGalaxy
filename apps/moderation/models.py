"""Moderation models (docs/04a-esquema-logico.md §3.10 and §4.3). Generic: a case points at any
target by type + id, so every domain app uses the same queue and decision flow (E-F3.5)."""

from __future__ import annotations

from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core.models import TimeStamped

OPEN_STATUSES = ("open", "in_progress", "waiting")


class ModerationCase(TimeStamped):
    class Kind(models.TextChoices):
        PUBLICATION = "publication", _("Publication")
        REVISION = "revision", _("Edit")
        CLAIM = "claim", _("Claim")
        REPORT = "report", _("Report")
        CORRECTION = "correction", _("Correction")
        REMOVAL = "removal", _("Removal request")
        DISPUTE = "dispute", _("Appeal")
        COLLECTION = "collection", _("Collection")
        RECOMMENDATION = "recommendation", _("Recommendation")
        MESSAGE = "message", _("Message reported as spam")

    class Priority(models.IntegerChoices):
        SECURITY = 1, _("Security")
        RIGHTS = 2, _("Rights")
        SPAM = 3, _("Spam")
        OTHER = 4, _("Other")

    class Status(models.TextChoices):
        OPEN = "open", _("Open")
        IN_PROGRESS = "in_progress", _("In progress")
        WAITING = "waiting", _("Waiting for the requester")
        DECIDED = "decided", _("Decided")
        CLOSED = "closed", _("Closed")

    class Decision(models.TextChoices):
        APPROVE = "approve", _("Approve")
        REJECT = "reject", _("Reject")
        HIDE = "hide", _("Hide")
        QUARANTINE = "quarantine", _("Quarantine")
        REMOVE = "remove", _("Remove")
        MERGE = "merge", _("Merge")

    class Reason(models.TextChoices):
        """Shown to the people involved, in their language (D-075 removal reasons + approvals)."""

        MEETS_RULES = "meets_rules", _("Follows the rules")
        SPAM = "spam", _("Spam")
        SCAM = "scam", _("Scam or dangerous link")
        OFFENSIVE = "offensive", _("Offensive or illegal")
        COPYRIGHT = "copyright", _("Copyright")
        DUPLICATE = "duplicate", _("Duplicate")
        INCOMPLETE = "incomplete", _("Missing or wrong information")
        OTHER_RULE = "other_rule", _("Other rule of conduct")
        CREATOR_REQUEST = "creator_request", _("Asked by the person who made it")

    target_type = models.CharField(max_length=40)
    target_id = models.BigIntegerField()
    kind = models.CharField(max_length=20, choices=Kind.choices)
    priority = models.PositiveSmallIntegerField(choices=Priority.choices, default=Priority.OTHER)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.OPEN)
    due_at = models.DateTimeField(null=True, blank=True)
    assigned_to_id = models.BigIntegerField(null=True, blank=True)
    checks = models.JSONField(default=dict, blank=True)
    decision = models.CharField(max_length=12, choices=Decision.choices, blank=True)
    decision_reason = models.CharField(max_length=20, choices=Reason.choices, blank=True)
    decision_note = models.TextField(blank=True)
    decided_by_id = models.BigIntegerField(null=True, blank=True)
    decided_at = models.DateTimeField(null=True, blank=True)
    appeal_of = models.OneToOneField(
        "self", null=True, blank=True, on_delete=models.PROTECT, related_name="appeal"
    )  # at most one appeal per case

    class Meta:
        indexes = (models.Index(fields=["status", "priority", "created_at"], name="moderation_inbox"),)
        constraints = (
            models.UniqueConstraint(
                fields=["target_type", "target_id", "kind"],
                # Appeals are already limited to one per case by `appeal_of`.
                condition=models.Q(status__in=OPEN_STATUSES) & ~models.Q(kind="dispute"),
                name="moderation_one_open_case_per_target",
            ),
            models.CheckConstraint(
                condition=models.Q(status__in=["open", "in_progress", "waiting", "decided", "closed"]),
                name="moderation_status_valid",
            ),
            models.CheckConstraint(
                condition=models.Q(status__in=["decided", "closed"]) | models.Q(decision=""),
                name="moderation_decision_only_when_decided",
            ),
        )

    def __str__(self) -> str:
        return f"{self.kind} {self.target_type}#{self.target_id} ({self.status})"


class Report(TimeStamped):
    class Kind(models.TextChoices):
        REPORT = "report", _("Report")
        CORRECTION = "correction", _("Correction")
        REMOVAL_REQUEST = "removal_request", _("Removal request")

    case = models.ForeignKey(ModerationCase, on_delete=models.CASCADE, related_name="reports")
    reporter_id = models.BigIntegerField(null=True, blank=True)  # null = no account
    contact_email = models.EmailField(blank=True)  # requests without an account; erased 90 days after closing
    kind = models.CharField(max_length=20, choices=Kind.choices)
    reason = models.CharField(max_length=20, choices=ModerationCase.Reason.choices)
    text = models.TextField(blank=True, max_length=2000)
    payload = models.JSONField(default=dict, blank=True)
    reporter_weight = models.FloatField(default=1.0)

    class Meta:
        constraints = (
            models.UniqueConstraint(
                fields=["case", "reporter_id"],
                condition=models.Q(reporter_id__isnull=False),
                name="moderation_one_report_per_person",
            ),
        )

    def __str__(self) -> str:
        return f"{self.kind} on case #{self.case_id}"


class BlockedEntry(TimeStamped):
    """Words and sites the team flags on every case (RF-MOD-02). A warning for the reviewer:
    nothing is refused automatically."""

    class Kind(models.TextChoices):
        TERM = "term", _("Word or phrase")
        SITE = "site", _("Site")

    kind = models.CharField(max_length=4, choices=Kind.choices)
    value = models.CharField(max_length=100)
    note = models.CharField(max_length=200, blank=True)
    created_by_id = models.BigIntegerField(null=True, blank=True)

    class Meta:
        constraints = (models.UniqueConstraint(fields=["kind", "value"], name="moderation_blocked_unique"),)

    def __str__(self) -> str:
        return f"{self.kind}: {self.value}"
