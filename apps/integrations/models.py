"""What other sites told us, kept here so that no page of ours waits for them
(docs/04a-esquema-logico.md §3.4)."""

from __future__ import annotations

from typing import ClassVar

from django.db import models

from apps.core.models import TimeStamped


class SourceSnapshot(TimeStamped):
    class Status(models.TextChoices):
        OK = "ok", "Ok"
        STALE = "stale", "The last look failed"
        GONE = "gone", "Not public anymore"

    source_key = models.CharField(max_length=80, unique=True)  # github:<number of the project>
    data = models.JSONField(default=dict)  # only the allowed facts (RF-IMP-02), see github.py
    etag = models.CharField(max_length=200, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.OK)
    error = models.CharField(max_length=20, blank=True)
    fetched_at = models.DateTimeField()  # the facts are from then
    checked_at = models.DateTimeField()  # last look, even if it failed

    class Meta:
        indexes: ClassVar[list[models.Index]] = [
            models.Index(fields=["checked_at"], name="integrations_due"),
        ]

    def __str__(self) -> str:
        return self.source_key
