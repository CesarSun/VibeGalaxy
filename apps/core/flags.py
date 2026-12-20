"""Feature flags (E-F3.5, docs/08-operacao.md §2): switch a feature off fast in an incident.

Flags are declared in code (key, default, label) by the app that owns the feature; the table
only stores what the team changed. Reads are cached briefly so pages do not hit the database
on every request.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from functools import wraps
from typing import Any

from django.core.cache import cache
from django.http import Http404, HttpRequest, HttpResponseBase
from django.utils.functional import Promise

CACHE_SECONDS = 30
_PREFIX = "vg:flag:"


@dataclass(frozen=True)
class Flag:
    key: str
    default: bool | Callable[[], bool]
    label: str | Promise
    help: str | Promise = ""

    def default_value(self) -> bool:
        return self.default() if callable(self.default) else self.default


_REGISTRY: dict[str, Flag] = {}


def register(flag: Flag) -> Flag:
    _REGISTRY[flag.key] = flag
    return flag


def registered() -> list[Flag]:
    return sorted(_REGISTRY.values(), key=lambda f: f.key)


def get(key: str) -> Flag:
    try:
        return _REGISTRY[key]
    except KeyError:
        raise KeyError(f"unknown feature flag {key!r}: declare it with apps.core.flags.register") from None


def is_enabled(key: str) -> bool:
    flag = get(key)
    cached = cache.get(_PREFIX + key)
    if cached is not None:
        return bool(cached)
    from apps.core.models import FeatureFlag

    stored = FeatureFlag.objects.filter(key=key).values_list("enabled", flat=True).first()
    value = flag.default_value() if stored is None else stored
    cache.set(_PREFIX + key, value, CACHE_SECONDS)
    return value


def is_overridden(key: str) -> bool:
    from apps.core.models import FeatureFlag

    return FeatureFlag.objects.filter(key=key).exists()


def set_enabled(key: str, enabled: bool, actor_id: int | None) -> bool:
    """Store the value; returns the previous effective value. Callers record the audit entry."""
    from apps.core.models import FeatureFlag

    previous = is_enabled(key)
    FeatureFlag.objects.update_or_create(key=key, defaults={"enabled": enabled, "updated_by_id": actor_id})
    cache.delete(_PREFIX + key)
    return previous


def flag_required(key: str) -> Callable[[Callable[..., HttpResponseBase]], Callable[..., HttpResponseBase]]:
    """View decorator: 404 while the flag is off (the route behaves as if it did not exist)."""
    get(key)

    def decorator(view: Callable[..., HttpResponseBase]) -> Callable[..., HttpResponseBase]:
        @wraps(view)
        def wrapper(request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponseBase:
            if not is_enabled(key):
                raise Http404
            return view(request, *args, **kwargs)

        return wrapper

    return decorator
