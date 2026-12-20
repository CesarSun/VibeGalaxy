"""Moderation background tasks (discovered by Procrastinate)."""

from __future__ import annotations

from procrastinate.contrib.django import app

from apps.moderation import services


@app.periodic(cron="41 3 * * *")
@app.task(
    name="moderation.erase_old_contacts", queue="default", queueing_lock="moderation.erase_old_contacts"
)
def erase_old_contacts(timestamp: int) -> int:
    return services.erase_old_contacts()
