from django.apps import AppConfig


class IdentityConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.identity"
    label = "identity"

    def ready(self) -> None:
        from apps.identity import emails, flags, roles, signals  # noqa: F401

        roles.install()
        emails.install()
