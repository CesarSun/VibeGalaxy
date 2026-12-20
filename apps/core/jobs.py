"""Run work in the background (E-F3.5, D-078).

`enqueue(task, **kwargs)` is the only way the apps start a task. In prod it defers the job to
the Procrastinate queue (same database transaction: if the request fails, the job is never
queued). Locally and in tests (`TASKS_EAGER`) the task runs in-process right after the commit.
"""

from __future__ import annotations

from typing import Any

from django.conf import settings
from django.db import transaction
from procrastinate.tasks import Task


def enqueue(task: Task[Any, Any, Any], **kwargs: Any) -> None:
    if settings.TASKS_EAGER:
        transaction.on_commit(lambda: task(**kwargs), robust=False)
    else:
        task.defer(**kwargs)
