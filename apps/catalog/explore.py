"""Explore (E-F4.5 part 1; D-047, D-051, D-088): the catalog with filters, the search on the
same screen, the highlight and the guided answer. Reads only through `services.public()`."""

from __future__ import annotations

import unicodedata
from collections.abc import Mapping
from dataclasses import dataclass, fields, replace
from datetime import timedelta
from typing import Any
from urllib.parse import urlencode

from django.contrib.postgres.search import TrigramWordSimilarity
from django.db.models import Case, Exists, F, Func, OuterRef, Q, QuerySet, Value, When
from django.db.models.functions import Coalesce
from django.urls import reverse
from django.utils import timezone

from apps.catalog import needs, services
from apps.catalog.models import Need, Product, ProductNeed, ProductTranslation, Tri
from apps.creators import services as creators

PER_PAGE = 24
WORDS_MAX = 8
QUERY_MAX = 100
SORTS = ("relevance", "recent", "recommended", "updated")
DEVICE_PLATFORMS = ("windows", "macos", "linux", "android", "ios")  # "web" is the browser filter
PRICES = {
    "free": (Product.Price.FREE, Product.Price.FREEMIUM, Product.Price.DONATION),
    "paid": (Product.Price.PAID, Product.Price.SUBSCRIPTION),
}
# Words that say nothing about what the person wants (guided answer).
STOP = frozenset(
    {
        "algo",
        "algum",
        "alguma",
        "and",
        "com",
        "como",
        "con",
        "for",
        "gostaria",
        "mais",
        "meu",
        "meus",
        "mine",
        "minha",
        "minhas",
        "mis",
        "my",
        "necesito",
        "need",
        "para",
        "pra",
        "preciso",
        "que",
        "queria",
        "quero",
        "quiero",
        "sem",
        "sin",
        "some",
        "something",
        "the",
        "uma",
        "umas",
        "una",
        "uns",
        "want",
        "with",
        "without",
    }
)


@dataclass(frozen=True)
class Query:
    q: str = ""
    format: str = ""
    browser: bool = False
    need: str = ""
    price: str = ""
    open_source: bool = False
    stage: str = ""
    independent: bool = False
    platform: str = ""
    recommended: bool = False
    sort: str = ""
    tab: str = "items"
    page: int = 1

    @property
    def filtered(self) -> bool:
        return any(
            (
                self.format,
                self.browser,
                self.need,
                self.price,
                self.open_source,
                self.stage,
                self.independent,
                self.platform,
                self.recommended,
            )
        )

    @property
    def sorting(self) -> str:
        if self.sort in SORTS and (self.sort != "relevance" or self.q):
            return self.sort
        return "relevance" if self.q else "recent"

    def url(self, **changes: Any) -> str:
        """Address of this page with some values changed; defaults are left out."""
        changed = replace(self, **{"page": 1, **changes})
        params: dict[str, str] = {}
        for item in fields(changed):
            value = getattr(changed, item.name)
            if value in ("", False, None) or (item.name, value) in (("tab", "items"), ("page", 1)):
                continue
            params[item.name] = "1" if value is True else str(value)
        return f"{reverse('catalog:explore')}?{urlencode(params)}" if params else reverse("catalog:explore")


def parse(data: Mapping[str, str]) -> Query:
    """Read the address; anything unknown is ignored, never an error."""
    page = data.get("page", "1")
    return Query(
        q=" ".join(data.get("q", "").split())[:QUERY_MAX],
        format=data.get("format", "") if data.get("format") in Product.Format.values else "",
        browser=data.get("browser") == "1",
        need=data.get("need", "")[:50],
        price=data.get("price", "") if data.get("price") in PRICES else "",
        open_source=data.get("open_source") == "1",
        stage=data.get("stage", "") if data.get("stage") in Product.Stage.values else "",
        independent=data.get("independent") == "1",
        platform=data.get("platform", "") if data.get("platform") in DEVICE_PLATFORMS else "",
        recommended=data.get("recommended") == "1",
        sort=data.get("sort", "") if data.get("sort") in SORTS else "",
        tab="people" if data.get("tab") == "people" else "items",
        page=min(int(page), 1000) if page.isdecimal() and int(page) > 0 else 1,
    )


def plain(text: str) -> str:
    folded = unicodedata.normalize("NFKD", text.casefold())
    return "".join(c for c in folded if not unicodedata.combining(c))


def _words(text: str) -> list[str]:
    return [w for w in text.split() if w][:WORDS_MAX]


def _filtered(query: Query) -> QuerySet[Product]:
    products = services.public()
    if query.format:
        products = products.filter(format=query.format)
    if query.browser:
        products = products.filter(Q(runs_in_browser=Tri.YES) | Q(platforms__contains=["web"]))
    if query.need:
        chosen = ProductNeed.objects.filter(product=OuterRef("pk"), need__key=query.need)
        products = products.filter(Exists(chosen))
    if query.price:
        products = products.filter(price_model__in=PRICES[query.price])
    if query.open_source:
        products = products.filter(open_source=Tri.YES)
    if query.stage:
        products = products.filter(stage=query.stage)
    if query.independent:
        products = products.filter(creators.independent_q("creator__"))
    if query.platform:
        products = products.filter(platforms__contains=[query.platform])
    if query.recommended:
        ids = services.recommended_ids()
        products = products.filter(pk__in=ids) if ids is not None else products.none()
    return products


def _searched(products: QuerySet[Product], text: str) -> QuerySet[Product]:
    """Every word somewhere (name, creator, texts in any language); small typos in the name."""
    texts = ProductTranslation.objects.filter(product=OuterRef("pk"))
    for word in _words(text):
        in_texts = texts.filter(
            Q(tagline__unaccent__icontains=word) | Q(description__unaccent__icontains=word)
        )
        products = products.filter(
            Q(name__unaccent__icontains=word)
            | Q(name__unaccent__trigram_word_similar=word)
            | Q(creator__display_name__unaccent__icontains=word)
            | Exists(in_texts)
        )
    in_name = Case(When(name__unaccent__icontains=text, then=Value(1.0)), default=Value(0.0))
    likeness = TrigramWordSimilarity(plain(text), Func(F("name"), function="unaccent"))
    return products.annotate(rank=likeness + in_name)


@dataclass(frozen=True)
class Results:
    cards: list[dict[str, Any]]
    total: int
    more: bool


def results(query: Query, *, exclude: int | None = None) -> Results:
    products = _filtered(query)
    if query.q:
        products = _searched(products, query.q)
    if exclude is not None:
        products = products.exclude(pk=exclude)
    order = {
        "relevance": ("-rank", "-published_at", "-pk"),
        "updated": ("-updated_at", "-pk"),
        "recent": ("-published_at", "-pk"),
        "recommended": ("-recs", "-published_at", "-pk"),
    }[query.sorting]
    if query.sorting == "recommended":
        count = services.recommendation_count()
        products = products.annotate(recs=Coalesce(count, 0) if count is not None else Value(0))
    products = products.select_related("creator").prefetch_related("translations", "media").order_by(*order)
    total = products.count()
    start = (query.page - 1) * PER_PAGE
    page = list(products[start : start + PER_PAGE])
    return Results([services.card(p) for p in page], total, start + PER_PAGE < total)


def featured() -> Product | None:
    """Chosen by the team; otherwise the latest creation of an independent creator (D-088)."""
    live = services.public().select_related("creator").prefetch_related("translations", "media")
    chosen = live.filter(featured_at__isnull=False).order_by("-featured_at").first()
    return chosen or live.filter(creators.independent_q("creator__")).order_by("-published_at", "-pk").first()


def people(query: Query) -> list[dict[str, Any]]:
    return creators.cards(creators.search(query.q)) if query.q else []


def guided(text: str) -> list[dict[str, str]]:
    """For phrases ("I want to organize my bills"): up to 3 categories whose name, examples or
    words people use match, by the beginning of each word ("contas" finds "conta")."""
    words = [w for w in plain(text).split() if len(w) >= 3 and w not in STOP]
    if len(_words(text)) < 3 or not words:
        return []
    scored = []
    for need in Need.objects.filter(is_active=True).order_by("kind", "position"):
        # Every language: people may write in another one than the page.
        texts = [
            *need.names.values(),
            *need.hints.values(),
            *(w for ws in need.synonyms.values() for w in ws),
        ]
        bag = plain(" ".join(texts))
        stems = {w[:5] for w in bag.replace(",", " ").split() if len(w) >= 3}
        score = sum(1 for w in words if w[:5] in stems)
        if score:
            scored.append((score, need))
    scored.sort(key=lambda pair: -pair[0])
    return [
        {"key": need.key, "label": needs.label(need), "hint": needs.hint(need), "kind": need.kind}
        for _score, need in scored[:3]
    ]


def need_options() -> list[tuple[str, str]]:
    """Categories for the filter, in use by at least one live creation."""
    live = ProductNeed.objects.filter(need=OuterRef("pk"), product__in=services.public())
    found = Need.objects.filter(Exists(live)).order_by("kind", "position")
    return [(need.key, needs.label(need)) for need in found]


def pulse() -> dict[str, Any]:
    """The line under the title (D-095): when something last went live, and how many this week."""
    live = services.public().filter(published_at__isnull=False)
    last = live.order_by("-published_at").values_list("published_at", flat=True).first()
    if last is None:
        return {}
    today = timezone.localdate()
    week = live.filter(published_at__gte=timezone.now() - timedelta(days=7)).count()
    return {"days": (today - timezone.localtime(last).date()).days, "last": last, "week": week}
