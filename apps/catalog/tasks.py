"""Catalogue background tasks (discovered by Procrastinate)."""

from __future__ import annotations

from procrastinate.contrib.django import app

from apps.catalog import sources


@app.periodic(cron="23 * * * *")
@app.task(name="catalog.refresh_sources", queue="default", queueing_lock="catalog.refresh_sources")
def refresh_sources(timestamp: int) -> int:
    return sources.refresh_due()
