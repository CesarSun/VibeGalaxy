"""Public API of the `engagement` app.

Other apps must call only functions defined here (docs/04a-esquema-logico.md §1).

Saved creations (favorites, RF-COM-01) and recommendations (RF-COM-09, D-058) of the beta:
- saving is private: only totals are public;
- a recommendation is "I recommend" plus a reason of up to 280 letters, one per account and
  creation; nobody recommends what they made; new or suspect accounts, and texts with a
  blocked word or site, wait for the team (pending) before appearing.
"Trending in the community" (D-060) = creations with the most recommendations in 14 days.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import timedelta
from typing import Any

from django.db import transaction
from django.db.models import Count, OuterRef, QuerySet, Subquery
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _

from apps.audit import services as audit
from apps.catalog import services as catalog
from apps.catalog.models import Product
from apps.creators import services as creators
from apps.engagement.models import TEXT_MAX, TEXT_MIN, Favorite, Recommendation
from apps.identity.models import Level, User
from apps.moderation import services as moderation
from apps.moderation.models import ModerationCase

Status = Recommendation.Status
TARGET = "recommendation"
TRENDING_DAYS = 14
TRENDING_MIN = 3  # creations; below it the block shows the latest recommendations
STATE_MAX = 60  # slugs asked at once by a page


class EngagementRefused(Exception):
    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


# --- Saved -----------------------------------------------------------------------------------------


def toggle_saved(user: User, product: Product) -> bool:
    """Save or stop saving; returns whether it is saved now."""
    deleted, _rows = Favorite.objects.filter(user=user, product=product).delete()
    if deleted:
        return False
    Favorite.objects.get_or_create(user=user, product=product)
    return True


def saved_slugs(user: User, slugs: list[str]) -> list[str]:
    found = Favorite.objects.filter(user=user, product__slug__in=slugs[:STATE_MAX])
    return [slug for slug in found.values_list("product__slug", flat=True) if slug]


def saved(user: User) -> QuerySet[Product]:
    ids = Favorite.objects.filter(user=user).values("product_id")
    return catalog.for_cards(catalog.public().filter(pk__in=ids))


def saved_cards(user: User, limit: int | None = None) -> list[dict[str, Any]]:
    order = Favorite.objects.filter(user=user).order_by("-created_at").values_list("product_id", flat=True)
    ids = list(order[:limit] if limit else order)
    found = {p.pk: p for p in saved(user)}
    return [catalog.card(found[pk]) for pk in ids if pk in found]


# --- Recommendations -------------------------------------------------------------------------------


def _waits(user: User, text: str) -> bool:
    return user.level in (Level.NEW, Level.SUSPECT) or bool(moderation.screen([text], []))


def mine(user: User, product: Product) -> Recommendation | None:
    return Recommendation.objects.filter(user=user, product=product).first()


@transaction.atomic
def recommend(user: User, product: Product, text: str, language: str = "en") -> Recommendation:
    """Write (or rewrite) the recommendation of this account for this creation."""
    text = " ".join(text.split())
    if not catalog.public().filter(pk=product.pk).exists():
        raise EngagementRefused("not_found")
    if catalog.is_own(user, product):
        raise EngagementRefused("own")
    if len(text) < TEXT_MIN or len(text) > TEXT_MAX:
        raise EngagementRefused("length")
    found = Recommendation.objects.select_for_update().filter(user=user, product=product).first()
    if found is not None and found.status == Status.REMOVED:
        raise EngagementRefused("removed")
    waits = _waits(user, text)
    rec = found or Recommendation(user=user, product=product)
    rec.text, rec.language = text, language[:10]
    if waits:
        rec.status = Status.PENDING
    else:
        rec.status = Status.PUBLISHED
        rec.published_at = rec.published_at or timezone.now()
    rec.save()
    if waits:
        moderation.open_case(TARGET, rec.pk, ModerationCase.Kind.RECOMMENDATION)
    audit.record("recommendation.saved", target_type=TARGET, target_id=rec.pk, actor_id=user.pk)
    return rec


@transaction.atomic
def withdraw(user: User, product: Product) -> bool:
    rec = Recommendation.objects.filter(user=user, product=product).exclude(status=Status.REMOVED).first()
    if rec is None:
        return False
    _close_case(rec)
    rec.delete()
    return True


def _close_case(rec: Recommendation) -> None:
    case = moderation.queue().filter(target_type=TARGET, target_id=rec.pk).first()
    if case is not None:
        moderation.withdraw(case.pk)


@dataclass(frozen=True)
class Post:
    who: str
    who_url: str
    text: str
    language: str
    when: Any
    item: dict[str, Any] | None = None


def _authors(user_ids: set[int]) -> dict[int, tuple[str, str]]:
    found = creators.visible().filter(personal_user_id__in=user_ids)
    return {
        p.personal_user_id: (p.display_name, reverse("creators:profile", args=[p.handle]))
        for p in found
        if p.personal_user_id is not None
    }


def _posts(recs: list[Recommendation], with_item: bool = False) -> list[Post]:
    names = _authors({r.user_id for r in recs})
    cards = {}
    if with_item:
        products = catalog.for_cards(catalog.public().filter(pk__in={r.product_id for r in recs}))
        cards = {p.pk: catalog.card(p) for p in products}
    posts = []
    for rec in recs:
        if with_item and rec.product_id not in cards:
            continue
        name, url = names.get(rec.user_id, (_("A VibeGalaxy user"), ""))
        posts.append(Post(name, url, rec.text, rec.language, rec.published_at, cards.get(rec.product_id)))
    return posts


def live() -> QuerySet[Recommendation]:
    return Recommendation.objects.filter(status=Status.PUBLISHED, product__in=catalog.public())


def for_product(product: Product, limit: int = 20) -> tuple[list[Post], int]:
    found = live().filter(product=product).order_by("-published_at")
    return _posts(list(found[:limit])), found.count()


def by_user(user_id: int, limit: int = 50) -> list[Post]:
    found = live().filter(user_id=user_id).order_by("-published_at")[:limit]
    return _posts(list(found), with_item=True)


def own(user: User) -> list[tuple[Recommendation, dict[str, Any] | None]]:
    """The person's recommendations, also the ones waiting for the team."""
    recs = list(
        Recommendation.objects.filter(user=user).exclude(status=Status.REMOVED).order_by("-updated_at")
    )
    products = catalog.for_cards(catalog.public().filter(pk__in={r.product_id for r in recs}))
    cards = {p.pk: catalog.card(p) for p in products}
    return [(r, cards.get(r.product_id)) for r in recs]


def recommended_products() -> QuerySet[Recommendation, int]:
    """Ids of the live creations with at least one published recommendation (filter on Explore)."""
    return live().values_list("product_id", flat=True)


def recommendation_count() -> Subquery:
    """Published recommendations of the creation in the outer query; to order Explore by them."""
    rows = live().filter(product_id=OuterRef("pk")).order_by().values("product_id").annotate(n=Count("pk"))
    return Subquery(rows.values("n")[:1])


def most_recommended(limit: int = 5) -> list[tuple[int, int]]:
    """(creation id, published recommendations), most first; for "Most recommended" (D-090)."""
    rows = live().values("product_id").annotate(n=Count("pk")).order_by("-n", "product_id")[:limit]
    return [(row["product_id"], row["n"]) for row in rows]


def trending() -> tuple[str, list[Post]]:
    """("trending", posts) with the most recommended creations of 14 days, or ("latest", posts)."""
    since = timezone.now() - timedelta(days=TRENDING_DAYS)
    recent = live().filter(published_at__gte=since)
    counts = recent.values("product_id").annotate(n=Count("pk")).order_by("-n", "product_id")
    top = [row["product_id"] for row in counts[:6]]
    if len(top) >= TRENDING_MIN:
        best: dict[int, Recommendation] = {}
        for rec in recent.filter(product_id__in=top).order_by("-published_at"):
            best.setdefault(rec.product_id, rec)
        rank = Counter({row["product_id"]: row["n"] for row in counts[:6]})
        ordered = sorted(best.values(), key=lambda r: -rank[r.product_id])
        return "trending", _posts(ordered, with_item=True)
    return "latest", _posts(list(live().order_by("-published_at")[:6]), with_item=True)


# --- Moderation, page blocks, account lifecycle ----------------------------------------------------


def _apply(case: ModerationCase) -> None:
    rec = Recommendation.objects.select_for_update().filter(pk=case.target_id).first()
    if rec is None:
        return
    if case.decision == ModerationCase.Decision.APPROVE:
        rec.status = Status.PUBLISHED
        rec.published_at = rec.published_at or timezone.now()
    elif case.decision == ModerationCase.Decision.REMOVE:
        rec.status = Status.REMOVED
    else:
        rec.status = Status.HIDDEN
    rec.save(update_fields=["status", "published_at", "updated_at"])


def _present(case: ModerationCase) -> moderation.Presentation | None:
    rec = Recommendation.objects.select_related("product").filter(pk=case.target_id).first()
    if rec is None:
        return None
    names = _authors({rec.user_id})
    who = names.get(rec.user_id, (_("A VibeGalaxy user"), ""))[0]
    product = rec.product
    url = reverse("catalog:product", args=[product.slug]) if product.slug else ""
    return moderation.Presentation(
        title=_("Recommendation of “%(name)s”") % {"name": product.name},
        subtitle=_("Accounts that are new, or texts with a blocked word, wait for the team."),
        sender=who,
        url=url,
        texts=[moderation.Fact(_("Why they recommend"), rec.text)],
        checks=[moderation.Check(_("No blocked words or sites"), not moderation.screen([rec.text], []))],
    )


def _page(product: Product) -> dict[str, Any]:
    posts, total = for_product(product)
    return {"recommendations": posts, "recommend_total": total}


def forget(user_id: int) -> None:
    Favorite.objects.filter(user_id=user_id).delete()
    for rec in Recommendation.objects.filter(user_id=user_id):
        _close_case(rec)
        rec.delete()


def export(user: User) -> dict[str, Any]:
    return {
        "saved": list(Favorite.objects.filter(user=user).values_list("product__slug", flat=True)),
        "recommendations": [
            {"creation": r.product.slug, "text": r.text, "status": r.status, "date": r.updated_at.isoformat()}
            for r in Recommendation.objects.filter(user=user).select_related("product")
        ],
    }


def counts(product_ids: list[int]) -> dict[int, int]:
    """Public totals of saves per creation (never who)."""
    rows = Favorite.objects.filter(product_id__in=product_ids).values("product_id").annotate(n=Count("pk"))
    return {row["product_id"]: row["n"] for row in rows}


def _profile(profile: Any) -> dict[str, Any]:
    if profile.personal_user_id is None:
        return {}
    return {"recommendations": by_user(profile.personal_user_id)}


def install() -> None:
    creators.register_profile_extra(_profile)
    moderation.register_handler(TARGET, _apply)
    moderation.register_presenter(TARGET, _present)
    catalog.register_page_extra(_page)
