"""Public API of the `events` app.

Other apps must call only functions defined here (docs/04a-esquema-logico.md §1).

Counting without IP (E-F4.5 part 2, D-088; docs/04-arquitetura.md §8.1): the IP and the browser
name are only mixed, in memory, with a random key of the day; the result (`visitor`) is stored,
the key is deleted when the day is over. Each visitor counts once a day per thing.
"""

from __future__ import annotations

import hashlib
import hmac
import re
import secrets
import unicodedata
from dataclasses import dataclass
from datetime import date, timedelta

from django.core.cache import cache
from django.db import IntegrityError, transaction
from django.db.models import Count, Q, Sum
from django.utils import timezone

from apps.events.models import DaySecret, InteractionEvent, ProductDailyStats

Type = InteractionEvent.Type
KEEP_DAYS = 395  # raw events: 13 months (docs/06-seguranca.md); totals stay
TERM_MAX = 100
PER_VISITOR = 60  # events in RATE_WINDOW, more are ignored
RATE_WINDOW = 600
_ROBOT = re.compile(r"bot|crawl|spider|slurp|preview|fetch|monitor|headless|python|curl|wget|http", re.I)
_EMAIL = re.compile(r"\S+@\S+")
_DIGITS = re.compile(r"(?:\d[\s().+-]*){6,}")  # phone numbers, documents


def today() -> date:
    return timezone.localdate()


def _secret(day: date) -> str:
    key = f"vg:events:secret:{day.isoformat()}"
    found = cache.get(key)
    if found is None:
        try:
            with transaction.atomic():
                found = DaySecret.objects.get_or_create(day=day, defaults={"value": secrets.token_hex(32)})[
                    0
                ].value
        except IntegrityError:  # two requests created it at once
            found = DaySecret.objects.get(day=day).value
        cache.set(key, found, 3600)
    return str(found)


def is_robot(agent: str) -> bool:
    return not agent or bool(_ROBOT.search(agent))


def visitor(address: str, agent: str) -> str:
    """Pseudonym of today; tomorrow the same person is someone else."""
    mixed = hmac.new(_secret(today()).encode(), f"{address}|{agent[:300]}".encode(), hashlib.sha256)
    return mixed.hexdigest()[:32]


def allow(who: str) -> bool:
    """Limit per visitor, so a script cannot fill the table."""
    key = f"vg:events:rate:{who}"
    cache.add(key, 0, RATE_WINDOW)
    try:
        return cache.incr(key) <= PER_VISITOR
    except ValueError:  # expired between add and incr
        return True


def clean_term(text: str) -> str:
    """Searches are kept without what could identify someone (e-mails, phone numbers)."""
    text = unicodedata.normalize("NFKC", text).casefold()
    text = _DIGITS.sub(" # ", _EMAIL.sub(" @ ", text))
    return " ".join(text.split())[:TERM_MAX]


def _term_id(term: str) -> int:
    return int.from_bytes(hashlib.sha256(term.encode()).digest()[:8], "big") >> 1


def record(
    kind: str, *, target_type: str, target_id: int, who: str, props: dict[str, object] | None = None
) -> None:
    InteractionEvent.objects.bulk_create(
        [
            InteractionEvent(
                day=today(),
                type=kind,
                target_type=target_type,
                target_id=target_id,
                visitor=who,
                props=props or {},
            )
        ],
        ignore_conflicts=True,
    )


def view(product_id: int, who: str) -> None:
    record(Type.VIEW, target_type="product", target_id=product_id, who=who)


def click(product_id: int, who: str, to: str) -> None:
    record(Type.CLICK, target_type="product", target_id=product_id, who=who, props={"to": to})


def search(text: str, found: int, language: str, who: str) -> None:
    term = clean_term(text)
    if term:
        props = {"q": term, "n": max(0, min(found, 100_000)), "lang": language[:8]}
        record(Type.SEARCH, target_type="term", target_id=_term_id(term), who=who, props=props)


# --- Totals ----------------------------------------------------------------------------------------


def add_up(day: date) -> int:
    """Totals of one day per creation (run again as the day goes on; the last run wins)."""
    counts = (
        InteractionEvent.objects.filter(day=day, target_type="product")
        .values("target_id")
        .annotate(views=Count("pk", filter=Q(type=Type.VIEW)), clicks=Count("pk", filter=Q(type=Type.CLICK)))
    )
    rows = [
        ProductDailyStats(product_id=c["target_id"], day=day, views=c["views"], outbound_clicks=c["clicks"])
        for c in counts
    ]
    ProductDailyStats.objects.bulk_create(
        rows,
        update_conflicts=True,
        unique_fields=["product_id", "day"],
        update_fields=["views", "outbound_clicks"],
    )
    return len(rows)


def totals(product_ids: list[int], days: int = 30) -> dict[int, tuple[int, int]]:
    """(views, outbound clicks) per creation in the last `days` days, today included: past days
    from the daily totals, today from the raw events (the totals of today are not final yet)."""
    if not product_ids:
        return {}
    now = today()
    found: dict[int, list[int]] = {pk: [0, 0] for pk in product_ids}
    past = (
        ProductDailyStats.objects.filter(
            product_id__in=product_ids, day__gte=now - timedelta(days=days - 1), day__lt=now
        )
        .values("product_id")
        .annotate(views=Sum("views"), clicks=Sum("outbound_clicks"))
    )
    live = (
        InteractionEvent.objects.filter(day=now, target_type="product", target_id__in=product_ids)
        .values("target_id")
        .annotate(views=Count("pk", filter=Q(type=Type.VIEW)), clicks=Count("pk", filter=Q(type=Type.CLICK)))
    )
    for row in past:
        found[row["product_id"]][0] += row["views"] or 0
        found[row["product_id"]][1] += row["clicks"] or 0
    for today_row in live:
        found[today_row["target_id"]][0] += today_row["views"]
        found[today_row["target_id"]][1] += today_row["clicks"]
    return {pk: (v, c) for pk, (v, c) in found.items()}


def clean_up(now: date | None = None) -> None:
    """Old raw events go; keys of past days go, so their pseudonyms can never be redone."""
    now = now or today()
    InteractionEvent.objects.filter(day__lt=now - timedelta(days=KEEP_DAYS)).delete()
    DaySecret.objects.filter(day__lt=now).delete()


@dataclass(frozen=True)
class Numbers:
    views: int
    clicks: int
    searches: int
    missed: int


def numbers(day: date | None = None) -> Numbers:
    found = InteractionEvent.objects.filter(day=day or today()).aggregate(
        views=Count("pk", filter=Q(type=Type.VIEW)),
        clicks=Count("pk", filter=Q(type=Type.CLICK)),
        searches=Count("pk", filter=Q(type=Type.SEARCH)),
        missed=Count("pk", filter=Q(type=Type.SEARCH, props__n=0)),
    )
    return Numbers(found["views"], found["clicks"], found["searches"], found["missed"])


@dataclass(frozen=True)
class Missed:
    term: str
    people: int
    last: date


def missed_searches(days: int = 30, limit: int = 100) -> list[Missed]:
    """Searches that found nothing: words to add to the categories, or what people miss."""
    since = today() - timedelta(days=days)
    rows = (
        InteractionEvent.objects.filter(type=Type.SEARCH, day__gte=since, props__n=0)
        .values("target_id")
        .annotate(people=Count("pk"))
        .order_by("-people")[:limit]
    )
    ids = [row["target_id"] for row in rows]
    latest: dict[int, InteractionEvent] = {}
    for event in InteractionEvent.objects.filter(
        type=Type.SEARCH, day__gte=since, target_id__in=ids
    ).order_by("day"):
        latest[event.target_id] = event
    return [
        Missed(str(latest[row["target_id"]].props.get("q", "")), row["people"], latest[row["target_id"]].day)
        for row in rows
        if row["target_id"] in latest
    ]
