"""Links of creations: validation, one form for comparing duplicates, and what a page says."""

from __future__ import annotations

import ipaddress
import re
from dataclasses import dataclass
from html.parser import HTMLParser
from urllib.parse import parse_qsl, unquote, urlencode, urlsplit

from apps.creators import services as creators

URL_MAX = 500
_TRACKING = {"fbclid", "gclid", "igshid", "mc_cid", "mc_eid", "ref_src"}
_GITHUB = re.compile(r"^/([\w.-]+)/([\w.-]+)(?:/(?:releases|issues|wiki)(?:/.*)?)?$", re.ASCII)
_AMAZON = re.compile(r"/(?:dp|gp/product)/([A-Za-z0-9]{10})(?:/|$)")
REPOSITORIES = frozenset({"github", "gitlab"})
# On these the address belongs to the platform, so nobody can put a code in the page header.
STORES = frozenset(creators.LINK_KINDS) - REPOSITORIES


@dataclass(frozen=True)
class Link:
    url: str
    normalized: str  # host + path, for duplicates and proofs; never used to open the page
    host: str
    kind: str


def parse(raw: str) -> Link | None:
    """None when it is not a public http(s) link."""
    url = raw.strip()
    if "://" not in url:
        url = "https://" + url
    try:
        parts = urlsplit(url)
        host, port = (parts.hostname or "").lower().rstrip("."), parts.port
        host = host.encode("idna").decode("ascii")
    except (ValueError, UnicodeError):
        return None
    if (
        len(url) > URL_MAX
        or parts.scheme not in ("http", "https")
        or "." not in host
        or parts.username
        or parts.password
        or port not in (None, 80, 443)
        or any(ch.isspace() or ord(ch) < 32 for ch in url)
    ):
        return None
    try:
        ipaddress.ip_address(host)
    except ValueError:
        pass
    else:
        return None  # a bare address says nothing about whose page it is
    host = host.removeprefix("www.")
    path = parts.path.rstrip("/")
    query = urlencode(
        sorted(
            (k, v)
            for k, v in parse_qsl(parts.query, keep_blank_values=True)
            if k.lower() not in _TRACKING and not k.lower().startswith("utm_")
        )
    )
    kind = creators.link_kind(url)
    if host == "github.com":
        path = path.lower().removesuffix(".git")
        if match := _GITHUB.match(path):
            path, query = f"/{match[1]}/{match[2]}", ""
    elif host == "gitlab.com":
        path, query = path.lower().split("/-/")[0].removesuffix(".git"), ""
    elif kind == "amazon" and (match := _AMAZON.search(path)):
        path, query = f"/dp/{match[1].upper()}", ""
    normalized = host + path + (f"?{query}" if query else "")
    if len(normalized) > URL_MAX:
        return None
    return Link(url=url, normalized=normalized, host=host, kind=kind)


def github_repository(link: Link) -> tuple[str, str] | None:
    """(owner, name) when the link is a project on GitHub."""
    names = link.normalized.split("/")
    return (names[1], names[2]) if link.host == "github.com" and len(names) == 3 else None


def github_owner(link: Link) -> str:
    """The person or company when the link is a whole GitHub profile, or ''."""
    host, _, path = link.normalized.partition("/")
    return path if host == "github.com" and re.fullmatch(r"[a-z0-9-]{1,39}", path) else ""


def repository_file(link: Link, filename: str) -> str:
    """Address of a file on the repository's default branch, or '' when this is no repository."""
    host, _, path = link.normalized.partition("/")
    names = path.split("/")
    if not all(re.fullmatch(r"[\w.-]+", name, re.ASCII) and set(name) != {"."} for name in names):
        return ""
    if host == "github.com" and len(names) == 2:
        return f"https://raw.githubusercontent.com/{path}/HEAD/{filename}"
    if host == "gitlab.com" and len(names) >= 2:
        return f"https://gitlab.com/{path}/-/raw/HEAD/{filename}"
    return ""


class _Head(HTMLParser):
    """Title and <meta> of the page header. Stops at <body>: text typed by visitors
    (comments, reviews) lives there and must never count as a proof."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.metas: list[tuple[str, str]] = []
        self._in_title = False
        self._done = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "body":
            self._done = True
        if self._done:
            return
        if tag == "title":
            self._in_title = not self.title
        elif tag == "meta":
            found = {k: v or "" for k, v in attrs}
            self.metas.append((found.get("name") or found.get("property") or "", found.get("content", "")))

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        elif tag == "head":
            self._done = True

    def handle_data(self, data: str) -> None:
        if self._in_title and not self._done:
            self.title += data


def _head(html: str) -> _Head:
    parser = _Head()
    parser.feed(html)
    return parser


def has_site_code(html: str, code: str) -> bool:
    return any(
        name.strip().lower() == "vibegalaxy" and content.strip() == code
        for name, content in _head(html).metas
    )


def suggest_name(link: Link, html: str = "") -> str:
    """A starting point for the name; the person edits it. Only the name: descriptions are never
    copied, each page is written in the person's own words."""
    if link.kind in REPOSITORIES and "/" in link.normalized:
        return unquote(link.normalized.rsplit("/", 1)[-1]).replace("-", " ").replace("_", " ").strip()
    if html:
        head = _head(html)
        metas = {name.lower(): content for name, content in reversed(head.metas)}
        title = " ".join((metas.get("og:title") or head.title or metas.get("og:site_name", "")).split())
        name = re.split(r"\s+[|·—–-]\s+|:\s", title)[0].strip()  # noqa: RUF001 - real separators
        if name:
            return name
    return link.host.split(".")[0].replace("-", " ").capitalize() if link.kind not in STORES else ""


def suggest_format(link: Link) -> str:
    return {
        "itch": "game",
        "steam": "game",
        "amazon": "book",
        "play_store": "software",
        "app_store": "software",
    }.get(link.kind, "")
