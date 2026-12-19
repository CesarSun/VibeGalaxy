"""Public API of the `audit` app.

Other apps must call only functions defined here (docs/04a-esquema-logico.md §1).
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from contextlib import contextmanager

from django.db import connection, transaction

from apps.audit.models import OVERRIDE, AuditLog
from apps.core.request_id import current_request

# Values allowed in `data`: ids, field names and reason codes, never free text or personal data.
Scalar = int | bool | str | None
MAX_TEXT = 64


def _validate(data: Mapping[str, object]) -> dict[str, object]:
    clean: dict[str, object] = {}
    for key, value in data.items():
        items = value if isinstance(value, list | tuple) else [value]
        for item in items:
            if not isinstance(item, int | bool | str | type(None)):
                raise TypeError(f"audit data {key!r}: only ids, names and codes are allowed")
            if isinstance(item, str) and (len(item) > MAX_TEXT or "@" in item):
                raise ValueError(f"audit data {key!r}: text too long or looks like personal data")
        clean[key] = list(items) if isinstance(value, list | tuple) else value
    return clean


def _current_actor_id() -> int | None:
    """User of the current request, if any. Resolved only when something is recorded."""
    request = current_request()
    user = getattr(request, "user", None)
    if user is not None and user.is_authenticated:
        return int(user.pk)
    return None


def record(
    action: str,
    *,
    target_type: str,
    target_id: int | str = "",
    data: Mapping[str, object] | None = None,
    actor_id: int | None = None,
) -> None:
    """Append one audit entry. `actor_id` defaults to the signed-in user of the current request."""
    AuditLog.objects.create(
        actor_id=actor_id if actor_id is not None else _current_actor_id(),
        action=action,
        target_type=target_type,
        target_id=str(target_id),
        data=_validate(data or {}),
    )


@contextmanager
def _override() -> Iterator[None]:
    """Lift the append-only rule for the current transaction only (model guard + DB trigger)."""
    with transaction.atomic():
        if connection.vendor == "postgresql":
            with connection.cursor() as cursor:
                cursor.execute("SET LOCAL vibegalaxy.audit_override = 'on'")
        token = OVERRIDE.set(True)
        try:
            yield
        finally:
            OVERRIDE.reset(token)


def super_admin_delete(entry_ids: list[int], *, actor_id: int) -> int:
    """Delete entries (super admin only, enforced by the caller). Leaves an entry saying so."""
    ids = sorted(int(pk) for pk in entry_ids)
    with _override():
        deleted, _detail = AuditLog.objects.filter(pk__in=ids).delete()
    record("audit.entries_deleted", target_type="audit_log", data={"ids": ids}, actor_id=actor_id)
    return deleted


def super_admin_update(entry: AuditLog, changed_fields: list[str], *, actor_id: int) -> None:
    """Save edits to one entry (super admin only, enforced by the caller). Leaves an entry saying so."""
    entry.data = _validate(entry.data or {})
    with _override():
        entry.save()
    record(
        "audit.entry_changed",
        target_type="audit_log",
        target_id=entry.pk,
        data={"fields": sorted(changed_fields)},
        actor_id=actor_id,
    )
