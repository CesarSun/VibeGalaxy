"""What a creation helps with (RF-CAT-02, RF-CAT-07, D-082): one curated list in the person's words.

Games answer with a genre instead. A creation has up to three, the first is the main one, and
"other" is always possible: the team reads those answers to see what the list is missing. The list
lives in the database, in every public language, and the team changes it without a new version.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterable, Sequence

from django.conf import settings
from django.db import transaction
from django.db.models import Count, Q, QuerySet
from django.utils.translation import get_language

from apps.audit import services as audit
from apps.catalog.models import NEED_HINT_MAX, NEED_NAME_MAX, NEED_OTHER_MAX, Need, Product, ProductNeed

OTHER = "other"
MAX_NEEDS = 3
LANGUAGES: list[tuple[str, str]] = settings.PUBLIC_LANGUAGES
TARGET = "need"


class NeedRefused(Exception):
    def __init__(self, code: str, field: str = "") -> None:
        super().__init__(code)
        self.code = code
        self.field = field


# --- Reading ---------------------------------------------------------------------------------------


def _in_language(texts: dict[str, str]) -> str:
    return texts.get(get_language() or "en") or texts.get("en", "")


def label(need: Need) -> str:
    return _in_language(need.names)


def hint(need: Need) -> str:
    return _in_language(need.hints)


def split_words(text: str) -> list[str]:
    """Comma-separated words people use for a category, without repeats."""
    found: list[str] = []
    for part in text.split(","):
        word = " ".join(part.split())[:40]
        if word and word.casefold() not in (w.casefold() for w in found):
            found.append(word)
    return found[:30]


def synonyms(need: Need) -> list[str]:
    words = need.synonyms.get(get_language() or "en")
    return list(words) if words else []


def kind_for(product_format: str) -> str:
    return Need.Kind.GENRE if product_format == Product.Format.GAME else Need.Kind.NEED


def chosen(product: Product) -> list[Need]:
    """Main one first."""
    if product.pk is None:
        return []
    return [row.need for row in product.need_links.select_related("need").order_by("position")]


def names_of(product: Product) -> str:
    """For the page and the queue: "Take care of money, Study and learn"."""
    names = [label(need) for need in chosen(product)]
    return ", ".join([product.need_other, *names] if product.need_other else names)


def answers(product: Product) -> tuple[str, ...]:
    """The stored answer in the format the form uses."""
    first = (OTHER,) if product.need_other else ()
    return (*first, *(str(need.pk) for need in chosen(product)))


def options(kind: str, keep: Iterable[str] = ()) -> list[Need]:
    """What may be picked now, plus what this creation already had before it was switched off."""
    kept = [int(value) for value in keep if value.isdecimal()]
    return list(Need.objects.filter(kind=kind).filter(Q(is_active=True) | Q(pk__in=kept)))


# --- Choosing --------------------------------------------------------------------------------------


def clean(product: Product, product_format: str, values: Sequence[str], other: str) -> tuple[list[Need], str]:
    """Check an answer. Empty is fine for a draft; the checklist asks for it before sending."""
    picked = list(dict.fromkeys(value for value in values if value))
    if len(picked) > MAX_NEEDS:
        raise NeedRefused("invalid", "needs")
    text = ""
    if picked and picked[0] == OTHER:
        picked = picked[1:]
        text = " ".join(other.split())
        if not text:
            raise NeedRefused("required", "need_other")
        if len(text) > NEED_OTHER_MAX:
            raise NeedRefused("too_long", "need_other")
    found = {str(need.pk): need for need in options(kind_for(product_format), answers(product))}
    if any(value not in found for value in picked):
        raise NeedRefused("invalid", "needs")
    return [found[value] for value in picked], text


def store(product: Product, needs: list[Need]) -> None:
    product.need_links.all().delete()
    ProductNeed.objects.bulk_create(
        ProductNeed(product=product, need=need, position=position) for position, need in enumerate(needs)
    )


# --- The team's list ---------------------------------------------------------------------------------


def listed(kind: str) -> QuerySet[Need]:
    live = Count("product_links", filter=Q(product_links__product__status=Product.Status.PUBLISHED))
    return Need.objects.filter(kind=kind).annotate(live=live)


def other_answers(limit: int = 50) -> list[Product]:
    """What people wrote in "other", newest first: hints of what the list is missing."""
    seen = (Product.Status.IN_REVIEW, Product.Status.QUEUED, Product.Status.PUBLISHED)
    found = Product.objects.filter(status__in=seen).exclude(need_other="").order_by("-submitted_at", "-pk")
    return list(found[:limit])


def _free_key(name: str) -> str:
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    base = "-".join(re.findall(r"[a-z0-9]+", plain))[:40].strip("-") or "need"
    taken = set(Need.objects.filter(key__startswith=base).values_list("key", flat=True))
    return next(k for k in (base, *(f"{base}-{n}" for n in range(2, len(taken) + 3))) if k not in taken)


@transaction.atomic
def save(
    need: Need | None,
    *,
    names: dict[str, str],
    hints: dict[str, str],
    is_active: bool,
    actor_id: int,
    kind: str = Need.Kind.NEED,
    synonyms: dict[str, str] | None = None,
) -> Need:
    """Create or change an item. A name is needed in every language, so no page mixes them."""
    clean_names = {code: " ".join(names.get(code, "").split()) for code, _name in LANGUAGES}
    clean_hints = {code: " ".join(hints.get(code, "").split()) for code, _name in LANGUAGES}
    for code, name in clean_names.items():
        if not name:
            raise NeedRefused("required", f"name_{code}")
        if len(name) > NEED_NAME_MAX:
            raise NeedRefused("too_long", f"name_{code}")
        if len(clean_hints[code]) > NEED_HINT_MAX:
            raise NeedRefused("too_long", f"hint_{code}")
    if need is None:
        if kind not in Need.Kind.values:
            raise NeedRefused("invalid", "kind")
        last = Need.objects.filter(kind=kind).order_by("-position").first()
        need = Need(kind=kind, key=_free_key(clean_names["en"]), position=last.position + 1 if last else 0)
        action = "need.created"
    else:
        need = Need.objects.select_for_update().get(pk=need.pk)
        action = "need.changed"
    need.names, need.hints, need.is_active = clean_names, clean_hints, is_active
    if synonyms is not None:
        need.synonyms = {code: split_words(synonyms.get(code, "")) for code, _name in LANGUAGES}
    need.save()
    audit.record(action, target_type=TARGET, target_id=need.pk, actor_id=actor_id, data={"active": is_active})
    return need


@transaction.atomic
def move(need: Need, *, up: bool, actor_id: int) -> None:
    rows = list(Need.objects.select_for_update().filter(kind=need.kind))
    here = next(i for i, row in enumerate(rows) if row.pk == need.pk)
    there = here - 1 if up else here + 1
    if not 0 <= there < len(rows):
        return
    rows[here], rows[there] = rows[there], rows[here]
    for position, row in enumerate(rows):
        row.position = position
    Need.objects.bulk_update(rows, ["position"])
    audit.record("need.moved", target_type=TARGET, target_id=need.pk, actor_id=actor_id, data={"up": up})
