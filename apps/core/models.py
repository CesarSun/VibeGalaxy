"""Core models (docs/04a-esquema-logico.md §3): shared base classes and feature flags."""

from __future__ import annotations

from django.db import models


class TimeStamped(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class FeatureFlag(TimeStamped):
    """Stored state of a switch declared in code (apps.core.flags). No row = code default."""

    key = models.SlugField(max_length=64, unique=True)
    enabled = models.BooleanField()
    updated_by_id = models.BigIntegerField(null=True, blank=True)  # number only, like the audit log

    def __str__(self) -> str:
        return f"{self.key}={'on' if self.enabled else 'off'}"
