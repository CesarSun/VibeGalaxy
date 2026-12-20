"""Defer the `core.ping` task: proves web -> queue -> worker end to end (E-F3.5)."""

from __future__ import annotations

from typing import Any

from django.core.management.base import BaseCommand

from apps.core.jobs import enqueue
from apps.core.tasks import ping


class Command(BaseCommand):
    help = "Queue a test task. With the worker running, it logs 'task ping'."

    def handle(self, *args: Any, **options: Any) -> None:
        enqueue(ping, note="vg_ping")
        self.stdout.write("queued core.ping")
