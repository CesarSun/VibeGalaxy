"""Administration area ("Administração", D-074/D-075): menu registry and capability checks.

Lives in `core` so any app can add its section or check a capability without importing
`identity` (which owns roles). `identity` installs the checker at startup.

Capabilities (who has them is defined in apps/identity/roles.py):
  backoffice, manage_invites, view_accounts, suspend_accounts, set_level, delete_accounts,
  manage_roles, manage_super_admins, view_audit, edit_audit, moderate, curate
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

Checker = Callable[[Any, str], bool]


def _deny(user: Any, capability: str) -> bool:
    return False


_checker: Checker = _deny


def install_checker(checker: Checker) -> None:
    global _checker
    _checker = checker


def can(user: Any, capability: str) -> bool:
    """True if `user` may use `capability`. Anonymous users never can."""
    if user is None or not getattr(user, "is_authenticated", False):
        return False
    return _checker(user, capability)


@dataclass(frozen=True)
class Section:
    key: str
    label: Any  # lazy translation
    order: int
    capability: str
    url_name: str = ""  # empty = coming later (shown dashed, not clickable)
    pending: Callable[[], int] | None = None


_sections: dict[str, Section] = {}


def register(section: Section) -> None:
    _sections[section.key] = section


def sections_for(user: Any) -> list[Section]:
    return sorted((s for s in _sections.values() if can(user, s.capability)), key=lambda s: s.order)


@dataclass(frozen=True)
class Stat:
    """A number on the overview. Apps add theirs, so `identity` never imports them."""

    label: Any
    value: str
    url_name: str = ""


StatsSource = Callable[[], list[Stat]]
_stats: list[tuple[str, StatsSource]] = []


def register_stats(capability: str, source: StatsSource) -> None:
    _stats.append((capability, source))


def stats_for(user: Any) -> list[Stat]:
    return [stat for capability, source in _stats if can(user, capability) for stat in source()]


def pending_total(user: Any) -> int:
    return sum(s.pending() for s in sections_for(user) if s.pending is not None and s.url_name)
