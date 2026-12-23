"""Creations follow the account's lifecycle, without `identity` importing this app."""

from __future__ import annotations

from typing import Any

from django.dispatch import receiver

from apps.catalog import requests, services
from apps.creators.services import team_closing
from apps.identity.models import User
from apps.identity.services import account_deleting, account_exporting


@receiver(account_deleting)
def _release(sender: Any, user_id: int, **kwargs: Any) -> None:
    services.release_account(user_id)
    requests.forget(user_id)


@receiver(account_exporting)
def _export(sender: Any, user: User, **kwargs: Any) -> dict[str, Any]:
    return services.export_products(user) | requests.export(user)


@receiver(team_closing)
def _release_team(sender: Any, profile_id: int, **kwargs: Any) -> None:
    services.release_team(profile_id)
