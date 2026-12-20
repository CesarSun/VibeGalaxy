"""Notifications models (docs/04a-esquema-logico.md §3.11)."""

from __future__ import annotations

from django.db import models

from apps.core.models import TimeStamped


class EmailOutbox(TimeStamped):
    """One product e-mail. `context` holds only IDs and system texts: the message is rendered
    when it is sent, in `language`, by the builder the owning app registered (services.py).
    Sign-in codes never pass through here (they are sent directly by allauth)."""

    class Status(models.TextChoices):
        QUEUED = "queued"
        SENT = "sent"
        FAILED = "failed"

    user_id = models.BigIntegerField(null=True, blank=True)
    to_address = models.EmailField()
    template = models.CharField(max_length=80)
    language = models.CharField(max_length=10)
    context = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.QUEUED)
    attempts = models.PositiveSmallIntegerField(default=0)
    provider_message_id = models.CharField(max_length=200, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = (models.Index(fields=["status", "created_at"]),)
        constraints = (
            models.CheckConstraint(
                condition=models.Q(status__in=["queued", "sent", "failed"]), name="emailoutbox_status_valid"
            ),
        )

    def __str__(self) -> str:
        return f"{self.template} #{self.pk} ({self.status})"
