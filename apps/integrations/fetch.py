"""Read a public web page without becoming a door into our own network (SSRF,
docs/06-seguranca.md). Standard library only.

Rules: http/https on their normal ports; the name is resolved once, every address must be public,
and the connection goes to that same address (so DNS cannot change its answer in between); each
redirect goes through the same rules; total time and size are limited.
"""

from __future__ import annotations

import contextlib
import http.client
import ipaddress
import socket
import ssl
import threading
import time
from collections.abc import Mapping
from dataclasses import dataclass
from urllib.parse import quote, urljoin, urlsplit

MAX_BYTES = 512_000
DEADLINE = 8.0  # seconds, for the whole operation, redirects included
MAX_REDIRECTS = 4
PORTS = {"http": 80, "https": 443}
USER_AGENT = "Mozilla/5.0 (compatible; VibeGalaxy link check)"
# "Global" for Python, but they can carry a private IPv4 address inside.
_TRANSLATED = [ipaddress.ip_network(n) for n in ("64:ff9b::/96", "64:ff9b:1::/48", "2002::/16", "2001::/32")]


class FetchRefused(Exception):
    """Codes: invalid_url, blocked, other_site, unreachable."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


@dataclass(frozen=True)
class Page:
    url: str
    status: int
    text: str
    etag: str = ""


def _is_public(address: str) -> bool:
    ip = ipaddress.ip_address(address.split("%", 1)[0])
    if isinstance(ip, ipaddress.IPv6Address):
        if ip.ipv4_mapped is not None:
            ip = ip.ipv4_mapped
        elif any(ip in network for network in _TRANSLATED):
            return False
    return ip.is_global and not ip.is_multicast and not ip.is_reserved


def _resolve(host: str, port: int) -> str:
    """The address to connect to. Refuses the host if any of its addresses is not public."""
    try:
        found = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except (OSError, UnicodeError) as error:
        raise FetchRefused("unreachable") from error
    addresses = [str(entry[4][0]) for entry in found]
    if not addresses or not all(_is_public(address) for address in addresses):
        raise FetchRefused("blocked")
    return next((a for a in addresses if ":" not in a), addresses[0])


def _site(host: str) -> str:
    return host.lower().removeprefix("www.")


def _open(scheme: str, host: str, address: str, timeout: float) -> http.client.HTTPConnection:
    """A connection to `address` that still presents and verifies the name `host`."""
    port = PORTS[scheme]
    sock: socket.socket = socket.create_connection((address, port), timeout=timeout)
    if scheme == "https":
        try:
            sock = ssl.create_default_context().wrap_socket(sock, server_hostname=host)
        except BaseException:
            sock.close()
            raise
    connection = http.client.HTTPConnection(host, port, timeout=timeout)
    connection.default_port = port  # keeps ":443" out of the Host header
    connection.sock = sock
    return connection


def _get(
    url: str, stop_at: float, headers: Mapping[str, str] | None = None, body: bytes | None = None
) -> tuple[int, str, str, str]:
    """(status, redirect target, text, etag) of one request, without following redirects.
    With `body`, the request is a POST of that body."""
    try:
        parts = urlsplit(url)
        host, port = parts.hostname or "", parts.port
        host = host.encode("idna").decode("ascii")
    except (ValueError, UnicodeError) as error:
        raise FetchRefused("invalid_url") from error
    if parts.scheme not in PORTS or not host or parts.username or parts.password:
        raise FetchRefused("invalid_url")
    if port not in (None, PORTS[parts.scheme]):
        raise FetchRefused("blocked")
    address = _resolve(host, PORTS[parts.scheme])
    path = quote(parts.path or "/", safe="/%:@!$&'()*+,;=~-._")
    if parts.query:
        path += "?" + quote(parts.query, safe="/%:@!$&'()*+,;=~-._?")
    remaining = stop_at - time.monotonic()
    if remaining <= 0:
        raise FetchRefused("unreachable")
    connection: http.client.HTTPConnection | None = None
    timer: threading.Timer | None = None
    try:
        connection = _open(parts.scheme, host, address, remaining)
        sock = connection.sock

        def cut() -> None:  # a server that drips one byte at a time never hits the socket timeout
            with contextlib.suppress(OSError):
                socket.socket.shutdown(sock, socket.SHUT_RDWR)

        timer = threading.Timer(max(0.1, stop_at - time.monotonic()), cut)
        timer.daemon = True
        timer.start()
        sent = {"User-Agent": USER_AGENT, "Accept": "text/html,text/plain,*/*;q=0.5", **(headers or {})}
        connection.request("GET" if body is None else "POST", path, body=body, headers=sent)
        response = connection.getresponse()
        location = response.getheader("Location") or ""
        if response.status in (301, 302, 303, 307, 308) and location:
            return response.status, urljoin(url, location), "", ""
        body = response.read(MAX_BYTES)
        charset = response.headers.get_content_charset() or "utf-8"
        try:
            text = body.decode(charset, "replace")
        except LookupError:
            text = body.decode("utf-8", "replace")
        return response.status, "", text, response.getheader("ETag") or ""
    except (OSError, http.client.HTTPException, ValueError) as error:
        raise FetchRefused("unreachable") from error
    finally:
        if timer is not None:
            timer.cancel()
        if connection is not None:
            connection.close()


def fetch(
    url: str,
    *,
    same_site: bool = False,
    deadline: float = DEADLINE,
    headers: Mapping[str, str] | None = None,
) -> Page:
    """GET a public page. `same_site` refuses redirects to another host (needed for proofs:
    otherwise a site that forwards elsewhere would be "proven" by whoever owns the destination)."""
    stop_at = time.monotonic() + deadline
    site = _site(urlsplit(url).hostname or "")
    for _hop in range(MAX_REDIRECTS + 1):
        status, target, text, etag = _get(url, stop_at, headers)
        if not target:
            return Page(url=url, status=status, text=text, etag=etag)
        if same_site and _site(urlsplit(target).hostname or "") != site:
            raise FetchRefused("other_site")
        url = target
    raise FetchRefused("unreachable")


def post(
    url: str, data: Mapping[str, str], *, deadline: float = DEADLINE, headers: Mapping[str, str] | None = None
) -> Page:
    """POST a form to a public address; no redirects followed (used to finish a sign-in on GitHub)."""
    from urllib.parse import urlencode

    sent = {"Content-Type": "application/x-www-form-urlencoded", **(headers or {})}
    status, _target, text, etag = _get(url, time.monotonic() + deadline, sent, urlencode(data).encode())
    return Page(url=url, status=status, text=text, etag=etag)
