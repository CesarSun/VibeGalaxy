from django.apps import AppConfig


class ModerationConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.moderation"
    label = "moderation"

    def ready(self) -> None:
        from django.utils.translation import gettext_lazy as _

        from apps.core import backoffice

        # Shown dashed in the administration menu until the feature arrives (D-075).
        backoffice.register(backoffice.Section("moderation", _("Moderation queue"), 60, "moderate"))
