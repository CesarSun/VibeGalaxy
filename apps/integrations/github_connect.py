"""“Connect with GitHub” (D-086): proves that a person administers a project, public or private.

VibeGalaxy is a GitHub App with no permission beyond the default read of repository metadata.
The person authorizes it and installs it on the projects they choose. The access GitHub gives
back is used right away, only to list those projects and the person's role in each, and is
never stored. Without the App's settings, the option does not appear.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlencode

from django.conf import settings

from apps.integrations import fetch as web

SITE = "https://github.com"
API = "https://api.github.com"
DEADLINE = 6.0
PAGES = 3  # up to 300 projects per installation
ROLES = ("admin", "maintain")  # who counts as running the project


class ConnectRefused(Exception):
    """Codes: off, denied, unreachable."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


@dataclass(frozen=True)
class Project:
    full_name: str  # owner/name, lowercase
    homepage: str  # the "Website" field of the project
    private: bool
    runs_it: bool  # the person is an administrator or maintainer


@dataclass(frozen=True)
class Access:
    login: str
    projects: dict[str, Project]  # by full_name


def enabled() -> bool:
    return bool(
        settings.GITHUB_APP_CLIENT_ID and settings.GITHUB_APP_CLIENT_SECRET and settings.GITHUB_APP_SLUG
    )


def authorize_url(state: str, redirect_uri: str) -> str:
    query = {"client_id": settings.GITHUB_APP_CLIENT_ID, "redirect_uri": redirect_uri, "state": state}
    return f"{SITE}/login/oauth/authorize?{urlencode(query)}"


def install_url(state: str) -> str:
    return f"{SITE}/apps/{settings.GITHUB_APP_SLUG}/installations/new?{urlencode({'state': state})}"


def _json(page: web.Page) -> Any:
    try:
        return json.loads(page.text)
    except ValueError as error:
        raise ConnectRefused("unreachable") from error


def _token(code: str, redirect_uri: str) -> str:
    if not enabled():
        raise ConnectRefused("off")
    data = {
        "client_id": settings.GITHUB_APP_CLIENT_ID,
        "client_secret": settings.GITHUB_APP_CLIENT_SECRET,
        "code": code,
        "redirect_uri": redirect_uri,
    }
    try:
        page = web.post(
            f"{SITE}/login/oauth/access_token",
            data,
            deadline=DEADLINE,
            headers={"Accept": "application/json"},
        )
    except web.FetchRefused as error:
        raise ConnectRefused("unreachable") from error
    answer = _json(page) if page.status == 200 else {}
    token = answer.get("access_token") if isinstance(answer, dict) else None
    if not isinstance(token, str) or not token:
        raise ConnectRefused("denied")
    return token


def _ask(path: str, token: str) -> Any:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "Authorization": f"Bearer {token}",
    }
    try:
        page = web.fetch(f"{API}{path}", same_site=True, deadline=DEADLINE, headers=headers)
    except web.FetchRefused as error:
        raise ConnectRefused("unreachable") from error
    if page.status in (401, 403):
        raise ConnectRefused("denied")
    if page.status != 200:
        raise ConnectRefused("unreachable")
    return _json(page)


def _project(raw: Any) -> Project | None:
    if not isinstance(raw, dict) or not isinstance(raw.get("full_name"), str):
        return None
    permissions = raw.get("permissions") or {}
    homepage = raw.get("homepage")
    return Project(
        full_name=raw["full_name"].lower(),
        homepage=homepage.strip()[:500] if isinstance(homepage, str) else "",
        private=raw.get("private") is True,
        runs_it=any(permissions.get(role) is True for role in ROLES),
    )


def access(code: str, redirect_uri: str) -> Access:
    """Finishes the authorization and reads, once, the projects where the App is installed."""
    token = _token(code, redirect_uri)
    user = _ask("/user", token)
    login = user.get("login") if isinstance(user, dict) else None
    if not isinstance(login, str):
        raise ConnectRefused("unreachable")
    projects: dict[str, Project] = {}
    found = _ask("/user/installations?per_page=100", token)
    for installation in (found.get("installations") or []) if isinstance(found, dict) else []:
        number = installation.get("id") if isinstance(installation, dict) else None
        if not isinstance(number, int):
            continue
        for page in range(1, PAGES + 1):
            listed = _ask(f"/user/installations/{number}/repositories?per_page=100&page={page}", token)
            rows = listed.get("repositories") or [] if isinstance(listed, dict) else []
            for row in rows:
                if (project := _project(row)) is not None:
                    projects[project.full_name] = project
            if len(rows) < 100:
                break
    return Access(login=login[:60], projects=projects)
