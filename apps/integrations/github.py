"""Public projects on GitHub (E-F4.3, RF-IMP-01..03, D-085).

Only the official API, only public projects, only short facts: never the README, images, HTML or
the raw answer. No token: GitHub allows 60 requests an hour without one, enough for the beta.
Pages of the site read what is stored here and never wait for GitHub.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

from django.core.cache import cache
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from apps.integrations import fetch as web
from apps.integrations.models import SourceSnapshot

API = "https://api.github.com"
DEADLINE = 5.0
PAUSED = "integrations:github:paused"
PAUSE = 15 * 60  # after GitHub says "too many", nobody asks again for a while
REPOSITORIES_SHOWN = 30
LIST_KEPT = 10 * 60
_NO_RELEASE: dict[str, Any] = {"version": "", "platforms": [], "downloads": False}
_NAME = re.compile(r"[A-Za-z0-9._-]{1,100}")
_NO_LICENSE = ("", "NOASSERTION")
# What a file published for download says about where the project works.
_FILES = {
    "windows": (".exe", ".msi", ".msix"),
    "macos": (".dmg", ".pkg"),
    "linux": (".deb", ".rpm", ".appimage", ".flatpak", ".snap"),
    "android": (".apk",),
}


class GitHubRefused(Exception):
    """Codes: not_found (or private), limit, unreachable."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


@dataclass(frozen=True)
class Repository:
    """One line of the list shown when someone pastes a whole profile."""

    source_key: str
    name: str
    url: str
    description: str
    pushed_at: Any


def _ask(path: str, etag: str = "") -> tuple[Any, str]:
    """(answer, etag). The answer is None when nothing changed since `etag`."""
    if cache.get(PAUSED):
        raise GitHubRefused("limit")
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if etag:
        headers["If-None-Match"] = etag
    try:
        page = web.fetch(f"{API}{path}", same_site=True, deadline=DEADLINE, headers=headers)
    except web.FetchRefused as error:
        raise GitHubRefused("unreachable") from error
    if page.status == 304:
        return None, etag
    if page.status in (403, 429):
        cache.set(PAUSED, 1, PAUSE)
        raise GitHubRefused("limit")
    if page.status in (404, 410, 451):
        raise GitHubRefused("not_found")
    if page.status != 200:
        raise GitHubRefused("unreachable")
    try:
        return json.loads(page.text), page.etag
    except ValueError as error:
        raise GitHubRefused("unreachable") from error


def _text(value: Any, limit: int) -> str:
    return " ".join(value.split())[:limit] if isinstance(value, str) else ""


def _facts(raw: Any) -> dict[str, Any]:
    """Only what we are allowed to keep (RF-IMP-02)."""
    if not isinstance(raw, dict) or not isinstance(raw.get("id"), int) or raw.get("private") is not False:
        raise GitHubRefused("not_found")
    owner, spdx = raw.get("owner") or {}, (raw.get("license") or {}).get("spdx_id") or ""
    full_name = _text(raw.get("full_name"), 200)
    return {
        "id": raw["id"],
        "owner": _text(owner.get("login"), 60),
        "owner_id": owner.get("id"),
        "name": _text(raw.get("name"), 100),
        "url": f"https://github.com/{full_name}",
        "description": _text(raw.get("description"), 350),
        "homepage": _text(raw.get("homepage"), 500),
        "license": "" if spdx in _NO_LICENSE else _text(spdx, 40),
        "stars": int(raw.get("stargazers_count") or 0),
        "pushed_at": _text(raw.get("pushed_at"), 40),
        "archived": raw.get("archived") is True,
    }


def _release(full_path: str, before: dict[str, Any] | None = None) -> dict[str, Any]:
    """The latest version. Having none is normal; a failure keeps what was known before."""
    try:
        raw, _etag = _ask(f"{full_path}/releases/latest")
    except GitHubRefused as error:
        known = {} if error.code == "not_found" or before is None else before
        return {key: known.get(key, empty) for key, empty in _NO_RELEASE.items()}
    if not isinstance(raw, dict):
        return dict(_NO_RELEASE)
    names = [str(a.get("name", "")).lower() for a in raw.get("assets") or [] if isinstance(a, dict)]
    return {
        "version": _text(raw.get("tag_name"), 40),
        "platforms": [key for key, ends in _FILES.items() if any(n.endswith(ends) for n in names)],
        "downloads": bool(names),
    }


def _store(facts: dict[str, Any], etag: str) -> SourceSnapshot:
    now = timezone.now()
    snapshot, _created = SourceSnapshot.objects.update_or_create(
        source_key=f"github:{facts['id']}",
        defaults={
            "data": facts,
            "etag": etag[:200],
            "status": SourceSnapshot.Status.OK,
            "error": "",
            "fetched_at": now,
            "checked_at": now,
        },
    )
    return snapshot


def read(owner: str, name: str) -> SourceSnapshot:
    """Someone pasted the link of a project."""
    if not (_NAME.fullmatch(owner) and _NAME.fullmatch(name)) or {owner, name} & {".", ".."}:
        raise GitHubRefused("not_found")
    raw, etag = _ask(f"/repos/{owner}/{name}")
    facts = _facts(raw)
    return _store(facts | _release(f"/repositories/{facts['id']}"), etag)


def list_public(owner: str) -> list[Repository]:
    """Someone pasted a whole profile: the most recent public projects, without copies of others'."""
    if not _NAME.fullmatch(owner) or owner in (".", ".."):
        raise GitHubRefused("not_found")
    key = f"integrations:github:list:{owner.lower()}"
    kept: list[Repository] | None = cache.get(key)
    if kept is not None:
        return kept
    raw, _etag = _ask(f"/users/{owner}/repos?type=owner&sort=pushed&per_page={REPOSITORIES_SHOWN}")
    found = []
    for item in raw if isinstance(raw, list) else []:
        if not isinstance(item, dict) or item.get("fork"):
            continue
        facts = _facts(item)
        found.append(
            Repository(
                f"github:{facts['id']}",
                facts["name"],
                facts["url"],
                facts["description"],
                parse_datetime(facts["pushed_at"]),
            )
        )
    cache.set(key, found, LIST_KEPT)
    return found


def refresh(snapshot: SourceSnapshot) -> SourceSnapshot:
    """Look again (background job). The number of the project never changes, even when it gets
    another name or owner. Raises only when GitHub asks to slow down."""
    path = f"/repositories/{snapshot.data['id']}"
    now = timezone.now()
    try:
        # An answer kept from before is only reused when the last look went well.
        raw, etag = _ask(path, snapshot.etag if snapshot.status == SourceSnapshot.Status.OK else "")
        if raw is not None:
            return _store(_facts(raw) | _release(path, snapshot.data), etag)
        snapshot.fetched_at = now
        snapshot.status, snapshot.error = SourceSnapshot.Status.OK, ""
    except GitHubRefused as error:
        if error.code == "limit":
            raise
        gone = error.code == "not_found"
        # A bad day at GitHub keeps the last known facts, with their date.
        snapshot.status = SourceSnapshot.Status.GONE if gone else SourceSnapshot.Status.STALE
        snapshot.error = error.code
    snapshot.checked_at = now
    snapshot.save()
    return snapshot
