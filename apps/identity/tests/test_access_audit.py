"""Role and access changes are audited (RF-MOD-06); levels and roles exist (RF-ID-04/05)."""

from __future__ import annotations

import pytest
from django.contrib.auth.models import Group

from apps.audit.models import AuditLog
from apps.identity import services
from apps.identity.models import ROLE_GROUPS, Level, User

pytestmark = pytest.mark.django_db


def test_role_groups_exist() -> None:
    assert set(Group.objects.filter(name__in=ROLE_GROUPS).values_list("name", flat=True)) == set(ROLE_GROUPS)


def test_new_accounts_start_at_level_new() -> None:
    assert User.objects.create_user(email="a@example.test").level == Level.NEW


def test_adding_and_removing_roles_is_audited() -> None:
    user = User.objects.create_user(email="a@example.test")
    curator = Group.objects.get(name="curator")
    user.groups.add(curator)
    user.groups.remove(curator)
    actions = list(AuditLog.objects.order_by("pk").values_list("action", "data"))
    assert actions == [
        ("user.roles_added", {"roles": ["curator"]}),
        ("user.roles_removed", {"roles": ["curator"]}),
    ]


def test_staff_flag_change_is_audited_without_personal_data() -> None:
    user = User.objects.create_user(email="a@example.test")
    user.is_staff = True
    user.save()
    entry = AuditLog.objects.get(action="user.access_changed")
    assert entry.data == {"fields": ["is_staff"], "is_staff_now": True}


def test_last_login_update_is_not_audited() -> None:
    user = User.objects.create_user(email="a@example.test")
    user.save(update_fields=["last_login"])
    assert not AuditLog.objects.exists()


def test_privileged_means_staff_or_role() -> None:
    plain = User.objects.create_user(email="a@example.test")
    assert not services.is_privileged(plain)
    plain.groups.add(Group.objects.get(name="moderator"))
    assert services.is_privileged(plain)
    assert services.is_privileged(User.objects.create_user(email="b@example.test", is_staff=True))
