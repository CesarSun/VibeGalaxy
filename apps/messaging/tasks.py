"""Messaging background tasks (discovered by Procrastinate)."""

from __future__ import annotations

from procrastinate.contrib.django import app

from apps.messaging import services


@app.periodic(cron="7 4 * * *")
@app.task(name="messaging.clean_up", queue="default", queueing_lock="messaging.clean_up")
def clean_up(timestamp: int) -> int:
    return services.clean_up()
