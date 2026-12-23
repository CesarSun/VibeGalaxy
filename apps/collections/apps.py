from django.apps import AppConfig


class CollectionsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.collections"
    label = "collections"

    def ready(self) -> None:
        from django.utils.translation import gettext_lazy as _

        from apps.collections import services, signals  # noqa: F401
        from apps.core import backoffice

        services.install()
        backoffice.register(
            backoffice.Section("collections", _("Collections"), 36, services.CAPABILITY, "collections:manage")
        )
