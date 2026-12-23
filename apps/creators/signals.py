"""Profile lifecycle tied to the account, without `identity` importing this app (D-057)."""

from __future__ import annotations

from typing import Any

from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.creators import services, teams
from apps.identity.models import User
from apps.identity.services import account_deleting, account_exporting


@receiver(post_save, sender=User)
def _create_personal_profile(sender: type[User], instance: User, created: bool, **kwargs: Any) -> None:
    if created and not kwargs.get("raw"):
        services.ensure_personal_profile(instance)


@receiver(account_deleting)
def _anonymize(sender: Any, user_id: int, **kwargs: Any) -> None:
    teams.release_account(user_id)
    services.anonymize_personal_profile(user_id)


@receiver(account_exporting)
def _export(sender: Any, user: User, **kwargs: Any) -> dict[str, Any]:
    return services.export_profiles(user)
