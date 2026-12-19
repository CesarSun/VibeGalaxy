"""Audit of access changes (RF-MOD-06): roles, staff/superuser flags and account activation.

The actor is the signed-in user of the current request (admin), or "system" outside requests.
"""

from __future__ import annotations

from typing import Any

from django.contrib.auth.models import Group
from django.db.models.signals import m2m_changed, post_save, pre_save
from django.dispatch import receiver

from apps.audit import services as audit
from apps.identity.models import User

WATCHED_FIELDS = ("is_active", "is_staff", "is_superuser", "level")


@receiver(pre_save, sender=User)
def _remember_access_fields(
    sender: type[User], instance: User, update_fields: Any = None, **kwargs: Any
) -> None:
    if instance.pk is None or (update_fields is not None and not set(update_fields) & set(WATCHED_FIELDS)):
        instance._vg_previous_access = None  # type: ignore[attr-defined]
        return
    instance._vg_previous_access = (  # type: ignore[attr-defined]
        User.objects.filter(pk=instance.pk).values(*WATCHED_FIELDS).first()
    )


@receiver(post_save, sender=User)
def _audit_access_fields(sender: type[User], instance: User, created: bool, **kwargs: Any) -> None:
    previous = getattr(instance, "_vg_previous_access", None)
    if created or not previous or getattr(instance, "_vg_audited", False):
        return
    changed = sorted(field for field in WATCHED_FIELDS if previous[field] != getattr(instance, field))
    if changed:
        data = {f"{field}_now": getattr(instance, field) for field in changed}
        audit.record(
            "user.access_changed", target_type="user", target_id=instance.pk, data={"fields": changed, **data}
        )


@receiver(m2m_changed, sender=User.groups.through)
def _audit_roles(
    sender: Any, instance: Any, action: str, reverse: bool, pk_set: set[int] | None, **kwargs: Any
) -> None:
    if action not in {"post_add", "post_remove", "pre_clear"} or reverse:
        return
    if action == "pre_clear":
        names = sorted(instance.groups.values_list("name", flat=True))
        verb = "removed"
    else:
        names = sorted(Group.objects.filter(pk__in=pk_set or set()).values_list("name", flat=True))
        verb = "added" if action == "post_add" else "removed"
    if names:
        audit.record(f"user.roles_{verb}", target_type="user", target_id=instance.pk, data={"roles": names})
