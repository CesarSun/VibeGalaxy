"""Notifications background tasks (discovered by Procrastinate)."""

from __future__ import annotations

from django.db import transaction
from procrastinate import RetryStrategy
from procrastinate.contrib.django import app

from apps.notifications import services


@app.task(
    name="notifications.deliver", queue="email", retry=RetryStrategy(max_attempts=5, exponential_wait=10)
)
def deliver(outbox_id: int) -> str:
    with transaction.atomic():
        return services.deliver_now(outbox_id)


@app.periodic(cron="17 3 * * *")
@app.task(name="notifications.purge_sent", queue="default", queueing_lock="notifications.purge_sent")
def purge_sent(timestamp: int) -> int:
    return services.purge_sent()
