"""Send the test e-mail through the outbox and the queue (E-F3.5 acceptance: 3 languages)."""

from __future__ import annotations

from typing import Any

from django.conf import settings
from django.core.management.base import BaseCommand, CommandParser

from apps.notifications.services import send_email


class Command(BaseCommand):
    help = "Queue the test e-mail. Locally it is printed in this terminal."

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument("to")
        parser.add_argument("--language", choices=[code for code, _ in settings.LANGUAGES], default="en")

    def handle(self, *args: Any, **options: Any) -> None:
        row = send_email("notifications/test", options["to"], options["language"])
        self.stdout.write(f"queued e-mail #{row.pk} ({row.language})")
