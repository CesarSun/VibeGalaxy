"""Append-only audit log (docs/04a-esquema-logico.md §3.11, RF-MOD-06).

No foreign keys (rows survive account deletion) and no personal data: only ids, field names
and reason codes. On PostgreSQL a trigger blocks UPDATE, DELETE and TRUNCATE; the model
refuses the same operations so the rule also holds in code paths and on SQLite.
"""

from __future__ import annotations

from typing import Any, ClassVar

from django.db import models


class AppendOnlyError(RuntimeError):
    pass


class AuditLog(models.Model):
    actor_id = models.BigIntegerField(null=True, blank=True)  # null = system
    action = models.CharField(max_length=64)
    target_type = models.CharField(max_length=64)
    target_id = models.CharField(max_length=64, blank=True)
    data = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        indexes: ClassVar[list[models.Index]] = [
            models.Index(fields=["target_type", "target_id"], name="audit_target_idx"),
            models.Index(fields=["actor_id", "created_at"], name="audit_actor_idx"),
        ]

    def __str__(self) -> str:
        return f"{self.action} {self.target_type}:{self.target_id}"

    def save(self, *args: Any, **kwargs: Any) -> None:
        if not self._state.adding:
            raise AppendOnlyError("audit log rows cannot be changed")
        super().save(*args, **kwargs)

    def delete(self, *args: Any, **kwargs: Any) -> tuple[int, dict[str, int]]:
        raise AppendOnlyError("audit log rows cannot be deleted")
