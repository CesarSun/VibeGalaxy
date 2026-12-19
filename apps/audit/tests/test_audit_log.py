"""RF-MOD-06: the audit log only grows and holds no personal data."""

from __future__ import annotations

import pytest
from django.db import connection, transaction

from apps.audit import services
from apps.audit.models import AppendOnlyError, AuditLog

pytestmark = pytest.mark.django_db


def test_record_stores_ids_and_codes() -> None:
    services.record("user.roles_added", target_type="user", target_id=7, data={"roles": ["curator"]})
    entry = AuditLog.objects.get()
    assert entry.actor_id is None  # no request: system
    assert entry.target_id == "7"
    assert entry.data == {"roles": ["curator"]}


@pytest.mark.parametrize("value", ["someone@example.test", "x" * 65, {"nested": 1}])
def test_record_refuses_free_text_and_personal_data(value: object) -> None:
    with pytest.raises((TypeError, ValueError)):
        services.record("x", target_type="user", data={"field": value})


def test_rows_cannot_be_changed_or_deleted_in_code() -> None:
    services.record("x", target_type="user", target_id=1)
    entry = AuditLog.objects.get()
    entry.action = "y"
    with pytest.raises(AppendOnlyError):
        entry.save()
    with pytest.raises(AppendOnlyError):
        entry.delete()


@pytest.mark.skipif(connection.vendor != "postgresql", reason="trigger exists only on PostgreSQL")
@pytest.mark.parametrize(
    "sql", ["UPDATE audit_auditlog SET action = 'y'", "DELETE FROM audit_auditlog", "TRUNCATE audit_auditlog"]
)
def test_database_blocks_changes(sql: str) -> None:
    services.record("x", target_type="user", target_id=1)
    with pytest.raises(Exception, match="append-only"), transaction.atomic(), connection.cursor() as cursor:
        cursor.execute(sql)
    assert AuditLog.objects.count() == 1


# --- Super admin exception (D-071) -------------------------------------------------------------


def test_super_admin_can_delete_entries_but_it_leaves_a_trace() -> None:
    services.record("x", target_type="user", target_id=1)
    entry = AuditLog.objects.get()
    assert services.super_admin_delete([entry.pk], actor_id=99) == 1
    trace = AuditLog.objects.get()
    assert trace.action == "audit.entries_deleted"
    assert trace.actor_id == 99
    assert trace.data == {"ids": [entry.pk]}


def test_super_admin_can_edit_an_entry_but_it_leaves_a_trace() -> None:
    services.record("x", target_type="user", target_id=1)
    entry = AuditLog.objects.get()
    entry.action = "y"
    services.super_admin_update(entry, ["action"], actor_id=99)
    assert AuditLog.objects.get(pk=entry.pk).action == "y"
    assert AuditLog.objects.filter(action="audit.entry_changed", target_id=str(entry.pk)).exists()


def test_override_does_not_leak_outside_the_super_admin_call() -> None:
    services.record("x", target_type="user", target_id=1)
    services.super_admin_delete([], actor_id=99)
    with pytest.raises(AppendOnlyError):
        AuditLog.objects.first().delete()  # type: ignore[union-attr]


def test_only_super_admins_get_edit_and_delete_in_admin() -> None:
    from types import SimpleNamespace

    from django.contrib import admin

    model_admin = admin.site._registry[AuditLog]
    staff = SimpleNamespace(user=SimpleNamespace(is_superuser=False))
    boss = SimpleNamespace(user=SimpleNamespace(is_superuser=True))
    assert not model_admin.has_change_permission(staff)  # type: ignore[arg-type]
    assert not model_admin.has_delete_permission(staff)  # type: ignore[arg-type]
    assert model_admin.has_change_permission(boss)  # type: ignore[arg-type]
    assert model_admin.has_delete_permission(boss)  # type: ignore[arg-type]
    assert not model_admin.has_add_permission(boss)  # type: ignore[arg-type]
