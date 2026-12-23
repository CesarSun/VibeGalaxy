"""Public profiles (personal, team, unclaimed), memberships, domain verification."""

from django.apps import AppConfig


class CreatorsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.creators"
    label = "creators"

    def ready(self) -> None:
        from apps.creators import backoffice, emails, services, signals  # noqa: F401

        services.install()
        backoffice.install()
        emails.install()
