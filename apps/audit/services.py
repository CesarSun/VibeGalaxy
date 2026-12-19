"""Public API of the `audit` app.

Other apps must call only functions defined here (docs/04a-esquema-logico.md §1).
"""

from __future__ import annotations

from collections.abc import Mapping

from apps.audit.models import AuditLog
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
