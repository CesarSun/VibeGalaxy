"""Reading outside pages never reaches our own network (SSRF, docs/06-seguranca.md)."""

from __future__ import annotations

import contextlib
import socket
import sys
import threading
import time
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

import pytest

from apps.integrations.services import FetchRefused, fetch

module: Any = sys.modules["apps.integrations.fetch"]  # `services` also exports a function called fetch


def code(url: str, **kwargs: Any) -> str:
    with pytest.raises(FetchRefused) as error:
        fetch(url, **kwargs)
    return error.value.code


@pytest.mark.parametrize(
    "address",
    [
        "127.0.0.1",
        "10.0.0.8",
        "172.16.0.1",
        "192.168.1.1",
        "169.254.169.254",  # cloud metadata
        "100.64.0.1",
        "0.0.0.0",  # noqa: S104 - refused address, not a bind
        "224.0.0.1",
        "::1",
        "fe80::1%eth0",
        "fd00::1",
        "::ffff:127.0.0.1",
        "64:ff9b::7f00:1",
        "2002:7f00:1::",
    ],
)
def test_addresses_of_private_networks_are_not_public(address: str) -> None:
    assert not module._is_public(address)


def test_ordinary_addresses_are_public() -> None:
    assert module._is_public("93.184.215.14")
    assert module._is_public("2606:4700:4700::1111")


@pytest.mark.parametrize("url", ["http://127.0.0.1/", "http://localhost/", "http://[::1]/"])
def test_internal_urls_are_blocked(url: str) -> None:
    assert code(url) == "blocked"


def test_one_private_address_among_public_ones_blocks_the_host(monkeypatch: pytest.MonkeyPatch) -> None:
    def resolve(*args: Any, **kwargs: Any) -> list[Any]:
        return [(2, 1, 6, "", (ip, 80)) for ip in ("93.184.215.14", "10.0.0.1")]

    monkeypatch.setattr(socket, "getaddrinfo", resolve)
    assert code("http://mixed.example/") == "blocked"


@pytest.mark.parametrize("url", ["ftp://a.example/", "file:///etc/passwd", "http://u:p@a.example/", "nada"])
def test_other_schemes_and_credentials_are_refused(url: str) -> None:
    assert code(url) == "invalid_url"


def test_other_ports_are_refused() -> None:
    assert code("http://a.example:5433/") == "blocked"


# --- Against a real local server: only here the address rule is loosened, for the test hosts -------


class _Site(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        host = self.headers["Host"].split(":")[0]
        if self.path == "/slow":
            self.send_response(200)
            self.end_headers()
            try:
                for _ in range(100):
                    self.wfile.write(b"x")
                    self.wfile.flush()
                    time.sleep(0.05)
            except OSError:
                pass
            return
        targets = {
            "/inside": "http://intranet.example/",
            "/www": "http://www.site.example/",
            "/away": "http://other.example/",
            "/loop": "/loop",
        }
        if self.path in targets:
            self.send_response(302)
            self.send_header("Location", targets[self.path])
            self.end_headers()
            return
        body = f"olá from {host} {self.path}".encode() + b"." * (600_000 if self.path == "/big" else 0)
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: Any) -> None:
        pass


@pytest.fixture
def site(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    server = ThreadingHTTPServer(("127.0.0.1", 0), _Site)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True).start()

    def resolve(host: str, port: int) -> str:
        if host == "intranet.example":
            raise FetchRefused("blocked")
        return "127.0.0.1"

    monkeypatch.setattr(module, "_resolve", resolve)
    monkeypatch.setattr(module, "PORTS", {"http": server.server_port, "https": 443})
    yield
    server.shutdown()
    server.server_close()


@pytest.mark.usefixtures("site")
def test_page_is_read_with_its_own_host_name() -> None:
    page = fetch("http://site.example/página?q=ação")
    assert page.status == 200
    assert page.text.startswith("olá from site.example /p%C3%A1gina?q=a%C3%A7%C3%A3o")


@pytest.mark.usefixtures("site")
def test_size_is_limited() -> None:
    assert len(fetch("http://site.example/big").text) <= module.MAX_BYTES


@pytest.mark.usefixtures("site")
def test_redirects_follow_the_same_rules() -> None:
    assert code("http://site.example/inside") == "blocked"
    assert code("http://site.example/loop") == "unreachable"
    assert fetch("http://site.example/away").url == "http://other.example/"
    assert code("http://site.example/away", same_site=True) == "other_site"
    assert fetch("http://site.example/www", same_site=True).url == "http://www.site.example/"


@pytest.mark.usefixtures("site")
def test_a_server_that_drips_is_cut() -> None:
    before = time.monotonic()
    with contextlib.suppress(FetchRefused):  # cut while reading: refused, or what arrived so far
        fetch("http://site.example/slow", deadline=0.5)
    assert time.monotonic() - before < 2
