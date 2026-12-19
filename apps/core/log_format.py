"""Structured (JSON) log lines without personal data (docs/04-arquitetura.md, observability).

Only whitelisted fields are written. Attributes that Django attaches to records, such as the
`request` object, are never serialized, so headers, cookies and user data stay out of the logs.
"""

from __future__ import annotations

import json
import logging
from datetime import UTC, datetime

_OPTIONAL_FIELDS = ("status_code",)


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, object] = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
            "request_id": getattr(record, "request_id", "-"),
        }
        for field in _OPTIONAL_FIELDS:
            value = getattr(record, field, None)
            if isinstance(value, int | str):
                payload[field] = value
        if record.exc_info:
            payload["exc"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)
