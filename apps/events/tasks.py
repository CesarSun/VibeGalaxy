"""Events background tasks (discovered by Procrastinate)."""

from __future__ import annotations

from datetime import timedelta

from procrastinate.contrib.django import app

from apps.events import services


@app.periodic(cron="7 * * * *")
@app.task(name="events.add_up", queue="default", queueing_lock="events.add_up")
def add_up(timestamp: int) -> int:
    """Totals of today and of yesterday (late events of the night before)."""
    day = services.today()
    return services.add_up(day - timedelta(days=1)) + services.add_up(day)


@app.periodic(cron="17 0 * * *")
@app.task(name="events.clean_up", queue="default", queueing_lock="events.clean_up")
def clean_up(timestamp: int) -> None:
    services.clean_up()
