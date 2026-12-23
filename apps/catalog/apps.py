from django.apps import AppConfig


class CatalogConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.catalog"
    label = "catalog"

    def ready(self) -> None:
        from apps.catalog import backoffice, emails, requests, services, signals  # noqa: F401

        services.install()
        requests.install()
        backoffice.install()
        emails.install()
