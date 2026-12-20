"""Core background tasks. Discovered by Procrastinate (module name `tasks`)."""

from __future__ import annotations

import logging

from procrastinate.contrib.django import app

logger = logging.getLogger(__name__)


@app.task(name="core.ping", queue="default")
def ping(note: str = "") -> str:
    """Smoke test for the queue: `python manage.py vg_ping` defers it, the worker logs it."""
    logger.info("task ping", extra={"note": note[:80]})
    return "pong"
