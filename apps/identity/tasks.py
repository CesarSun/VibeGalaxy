"""Identity background tasks (discovered by Procrastinate)."""

from __future__ import annotations

from procrastinate.contrib.django import app

from apps.identity import services


@app.periodic(cron="53 3 * * *")
@app.task(
    name="identity.erase_refused_requests", queue="default", queueing_lock="identity.erase_refused_requests"
)
def erase_refused_requests(timestamp: int) -> int:
    return services.erase_refused_requests()
