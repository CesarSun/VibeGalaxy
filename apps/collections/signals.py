"""Follows go with the account; they are part of its export."""

from __future__ import annotations

from typing import Any

from django.dispatch import receiver

from apps.collections import services
from apps.identity.models import User
from apps.identity.services import account_deleting, account_exporting


@receiver(account_deleting)
def _forget(sender: Any, user_id: int, **kwargs: Any) -> None:
    services.forget(user_id)


@receiver(account_exporting)
def _export(sender: Any, user: User, **kwargs: Any) -> dict[str, Any]:
    return services.export(user)
