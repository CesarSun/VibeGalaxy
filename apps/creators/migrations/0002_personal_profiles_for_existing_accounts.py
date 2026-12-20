"""Accounts created before E-F4.1 get their personal profile (D-057)."""

from django.db import migrations


def create_profiles(apps, schema_editor):  # type: ignore[no-untyped-def]
    user_model = apps.get_model("identity", "User")
    profile_model = apps.get_model("creators", "CreatorProfile")
    membership_model = apps.get_model("creators", "CreatorMembership")
    for user in user_model.objects.filter(anonymized_at=None, personal_profile=None).iterator():
        profile = profile_model.objects.create(kind="personal", personal_user=user)
        membership_model.objects.create(user=user, profile=profile, role="owner")


class Migration(migrations.Migration):
    dependencies = [
        ("creators", "0001_initial"),
        ("identity", "0004_beta_invite_language"),
    ]

    operations = [migrations.RunPython(create_profiles, migrations.RunPython.noop)]
