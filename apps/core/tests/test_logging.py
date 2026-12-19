"""Structured logs: JSON lines with request id and no personal data."""

from __future__ import annotations

import json
import logging
import sys

from django.http import HttpRequest, HttpResponse
from django.test import Client, RequestFactory

from apps.core.log_format import JsonFormatter
from apps.core.request_id import RequestIdFilter, RequestIdMiddleware


def _record(msg: str = "hello %s", args: tuple[object, ...] = ("world",)) -> logging.LogRecord:
    return logging.LogRecord("apps.test", logging.WARNING, __file__, 1, msg, args, None)


def test_json_formatter_writes_whitelisted_fields_only() -> None:
    record = _record()
    record.request_id = "abc12345"
    record.request = HttpRequest()  # Django attaches this to django.request records
    record.status_code = 404
    line = json.loads(JsonFormatter().format(record))
    assert set(line) == {"ts", "level", "logger", "msg", "request_id", "status_code"}
    assert line["msg"] == "hello world"
    assert line["level"] == "WARNING"
    assert line["request_id"] == "abc12345"


def test_json_formatter_includes_exception() -> None:
    try:
        raise ValueError("boom")
    except ValueError:
        record = logging.LogRecord("apps.test", logging.ERROR, __file__, 1, "failed", (), sys.exc_info())
    line = json.loads(JsonFormatter().format(record))
    assert "ValueError: boom" in line["exc"]


def test_request_id_is_generated_and_echoed(client: Client) -> None:
    response = client.get("/en/")
    request_id = response["X-Request-ID"]
    assert len(request_id) == 32
    assert client.get("/en/")["X-Request-ID"] != request_id


def test_well_formed_incoming_request_id_is_kept(client: Client) -> None:
    response = client.get("/en/", headers={"x-request-id": "cdn-ray-123456"})
    assert response["X-Request-ID"] == "cdn-ray-123456"


def test_malformed_incoming_request_id_is_replaced(client: Client) -> None:
    response = client.get("/en/", headers={"x-request-id": "bad id\nwith newline"})
    assert response["X-Request-ID"] != "bad id\nwith newline"
    assert len(response["X-Request-ID"]) == 32


def test_log_records_carry_the_request_id_during_the_request() -> None:
    seen: list[str | None] = []
    log_filter = RequestIdFilter()

    def view(request: HttpRequest) -> HttpResponse:
        record = _record()
        log_filter.filter(record)
        seen.append(getattr(record, "request_id", None))
        return HttpResponse()

    response = RequestIdMiddleware(view)(RequestFactory().get("/"))
    assert seen == [response["X-Request-ID"]]

    outside = _record()
    log_filter.filter(outside)
    assert getattr(outside, "request_id", None) == "-"
