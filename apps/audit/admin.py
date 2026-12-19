from __future__ import annotations

from typing import Any

from django.contrib import admin
from django.db.models import QuerySet
from django.forms import ModelForm
from django.http import HttpRequest

from apps.audit import services
from apps.audit.models import AuditLog


def _actor(request: HttpRequest) -> int:
    if request.user.pk is None:
        raise PermissionError("signed-in super admin expected")
    return int(request.user.pk)


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    """Entries are created only by code. Only a super admin may edit or delete them (D-071),
    and every such change is itself recorded."""

    list_display = ("created_at", "action", "target_type", "target_id", "actor_id")
    list_filter = ("action", "target_type")
    search_fields = ("target_id", "=actor_id")
    date_hierarchy = "created_at"

    def has_add_permission(self, request: HttpRequest) -> bool:
        return False

    def has_change_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        return bool(request.user.is_superuser)

    def has_delete_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        return bool(request.user.is_superuser)

    def save_model(self, request: HttpRequest, obj: AuditLog, form: ModelForm[Any], change: bool) -> None:
        services.super_admin_update(obj, list(form.changed_data), actor_id=_actor(request))

    def delete_model(self, request: HttpRequest, obj: AuditLog) -> None:
        services.super_admin_delete([obj.pk], actor_id=_actor(request))

    def delete_queryset(self, request: HttpRequest, queryset: QuerySet[AuditLog]) -> None:
        services.super_admin_delete(list(queryset.values_list("pk", flat=True)), actor_id=_actor(request))
