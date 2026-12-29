"""Public API of the `catalog` app.

Other apps must call only functions defined here (docs/04a-esquema-logico.md §1).

E-F4.2 part 1 (D-081): start from a link, complete the draft, prove it is yours, send for
review, the team's decision, the public page. Every state change happens here and is audited.
"""

from __future__ import annotations

import re
import secrets
import unicodedata
import uuid
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import timedelta
from functools import partial
from typing import IO, Any

from django.core.cache import cache
from django.core.files.base import ContentFile, File
from django.db import IntegrityError, transaction
from django.db.models import Count, Q, QuerySet
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _

from apps.audit import services as audit
from apps.catalog import links, needs
from apps.catalog.models import (
    CONTENT_LANGUAGES,
    DESCRIPTION_MAX,
    DESCRIPTION_MIN,
    LIVE_STATUSES,
    NAME_MAX,
    NOTE_MAX,
    PLATFORMS,
    TAGLINE_MAX,
    DistributionLink,
    Need,
    OwnershipHistory,
    Product,
    ProductMedia,
    ProductTranslation,
    Tri,
)
from apps.core import backoffice, images
from apps.creators import services as creators
from apps.identity.models import Level, User
from apps.integrations import github_connect
from apps.integrations import services as integrations
from apps.moderation import services as moderation
from apps.notifications.services import send_email

TARGET = "product"
MAX_DRAFTS = 20
MAX_EXTRA_LINKS = 3
CHECKS_PER_HOUR = 30
TEAM_EMAIL = "curadoria@vibegalaxy.invalid"  # publishes the initial catalog (D-095); never a person
PROOF_FILE = "vibegalaxy.txt"
VERIFIED_FIRST = timedelta(days=1)
COVER_SIZE = (1280, 800)  # 16:10, like the cards
COVER_MAX_BYTES = 8 * 1024 * 1024
COVER_MAX_PIXELS = 64_000_000
Status, Mode, Proof = Product.Status, Product.Mode, Product.ProofStatus
Method = Product.ProofMethod
Role = DistributionLink.Role
EDITABLE = (Status.DRAFT, Status.REJECTED)
TRI_FIELDS = ("runs_in_browser", "needs_install", "needs_signup", "works_offline", "open_source", "uses_ai")


class PublishRefused(Exception):
    def __init__(self, code: str, field: str = "", product: Product | None = None) -> None:
        super().__init__(code)
        self.code = code
        self.field = field
        self.product = product


# --- Reading ---------------------------------------------------------------------------------------


def public() -> QuerySet[Product]:
    """The only query public pages may use."""
    return Product.objects.filter(status=Status.PUBLISHED, kind=Product.Kind.PROJECT)


def managed(user: User) -> QuerySet[Product]:
    """What this person sees in "Your creations"."""
    # What was sent for a team is the team's: whoever leaves it no longer reaches it.
    own = Q(submitted_by=user) & (Q(managed_by=None) | ~Q(managed_by__kind="team"))
    return Product.objects.filter(
        own | Q(managed_by__in=creators.editable_profiles(user).values("pk"))
    ).order_by("-updated_at", "-pk")


def is_own(user: User, product: Product) -> bool:
    """For judging, having sent it or being in the team in any role already counts."""
    return (
        product.submitted_by_id == user.pk
        or managed(user).filter(pk=product.pk).exists()
        or any(p is not None and creators.belongs_to(user, p) for p in (product.creator, product.managed_by))
    )


def original(product: Product) -> ProductTranslation:
    found = next((t for t in product.translations.all() if t.is_original), None)
    return found or ProductTranslation(product=product, language="en", is_original=True)


def cover_url(product: Product) -> str:
    media = next((m for m in product.media.all() if m.position == 0), None)
    return str(media.file.url) if media else ""


def link_of(product: Product, role: str) -> DistributionLink | None:
    return next((link for link in product.links.all() if link.role == role), None)


def card(product: Product) -> dict[str, Any]:
    """Data for the card components (COMP-22, COMP-26)."""
    return {
        "url": reverse("catalog:product", args=[product.slug]) if product.slug else "",
        "name": product.name or product.official_host,
        "tagline": original(product).tagline,
        "format": product.format or "software",
        "author": product.creator.display_name if product.creator else "",
        "price": "" if product.price_model == Product.Price.UNKNOWN else product.get_price_model_display(),
        "cover_url": cover_url(product),
        "slug": product.slug or "",
        "id": product.pk,
        "verified": has_badge(product),
    }


class _Works:
    """Installed into `creators` (public profile and directory)."""

    def profiles_with_works(self) -> QuerySet[Any, Any]:
        return public().values("creator_id")

    def summary(self, profile_ids: list[int]) -> dict[int, dict[str, Any]]:
        """Per profile: formats (most used first) and how many live creations."""
        rows = (
            public()
            .filter(creator_id__in=profile_ids)
            .values("creator_id", "format")
            .annotate(n=Count("pk"))
            .order_by("creator_id", "-n", "format")
        )
        found: dict[int, dict[str, Any]] = {}
        for row in rows:
            entry = found.setdefault(row["creator_id"], {"formats": [], "count": 0})
            entry["formats"].append(row["format"] or "software")
            entry["count"] += row["n"]
        return found

    def creators_making(self, fmt: str) -> QuerySet[Any, Any]:
        """Profiles with live creations of this format; "many" = more than one format."""
        if fmt == "many":
            many = (
                public()
                .values("creator_id")
                .annotate(kinds=Count("format", distinct=True))
                .filter(kinds__gt=1)
            )
            return many.values("creator_id")
        return public().filter(format=fmt).values("creator_id")

    def recent_creators(self, limit: int = 200) -> list[int]:
        """Profiles by their latest publication, newest first."""
        seen: list[int] = []
        for creator_id in (
            public().order_by("-published_at", "-pk").values_list("creator_id", flat=True)[:limit]
        ):
            if creator_id and creator_id not in seen:
                seen.append(creator_id)
        return seen

    def cards(self, profile_ids: list[int], limit: int | None) -> dict[int, list[dict[str, Any]]]:
        found: dict[int, list[dict[str, Any]]] = {}
        products = (
            public()
            .filter(creator_id__in=profile_ids)
            .select_related("creator")
            .prefetch_related("translations", "media")
            .order_by("-published_at", "-pk")
        )
        for product in products:
            row = found.setdefault(product.creator_id or 0, [])
            if limit is None or len(row) < limit:
                row.append(card(product))
        return found


# --- Start: a link and one question -----------------------------------------------------------------


def by_team(product: Product) -> bool:
    """A community page the team published (initial catalog): shown as "VibeGalaxy team"."""
    if product.publication_mode != Mode.COMMUNITY or product.submitted_by_id is None:
        return False
    return User.objects.filter(pk=product.submitted_by_id, email=TEAM_EMAIL).exists()


def can_suggest(user: User) -> bool:
    """Community pages need a Standard account or a role in the team (docs/06-seguranca.md)."""
    return (
        user.level in (Level.STANDARD, Level.TRUSTED)
        or backoffice.can(user, "moderate")
        or backoffice.can(user, "curate")
    )


def allow_check(user: User) -> bool:
    """Each check opens an outside page: a limit per person keeps it from being abused."""
    key = f"catalog:checks:{user.pk}"
    cache.add(key, 0, 3600)
    try:
        return cache.incr(key) <= CHECKS_PER_HOUR
    except ValueError:  # expired between the two calls
        return True


def _same(normalized: str, source_id: int | None) -> Q:
    """The same link, or the same GitHub project under another name."""
    same = Q(official_url_normalized=normalized)
    return same if source_id is None else same | Q(source_id=source_id)


def live_with(
    normalized: str, *, besides: Product | None = None, source_id: int | None = None
) -> Product | None:
    found = Product.objects.filter(_same(normalized, source_id), status__in=LIVE_STATUSES)
    if besides is not None:
        found = found.exclude(pk=besides.pk)
    return found.first()


def refuse_duplicate(
    normalized: str, *, besides: Product | None = None, source_id: int | None = None
) -> None:
    other = live_with(normalized, besides=besides, source_id=source_id)
    if other is not None:
        if other.status == Status.PUBLISHED:
            raise PublishRefused("duplicate", "link", other)
        raise PublishRefused("duplicate_waiting", "link")


def refuse_removed(normalized: str, source_id: int | None = None) -> None:
    """A page taken down can't come back as a suggestion; whoever made it can still publish it."""
    if Product.objects.filter(_same(normalized, source_id), status=Status.REMOVED).exists():
        raise PublishRefused("removed_before", "link")


def clean_link(raw: str, field_name: str) -> links.Link:
    link = links.parse(raw) if raw.strip() else None
    if link is None:
        raise PublishRefused("invalid_link" if raw.strip() else "required", field_name)
    return link


def start(
    user: User,
    url: str,
    *,
    mine: bool,
    money: str = "",
    sales_url: str = "",
    profile_id: int | None = None,
    language: str = "en",
) -> tuple[Product, bool]:
    """Create the draft, or return the one this person already has for the same link."""
    link = clean_link(url, "link")
    if not mine and not can_suggest(user):
        raise PublishRefused("level", "mine")
    if money not in Product.Money.values:
        raise PublishRefused("invalid", "money")
    sales = None
    if mine and money == Product.Money.SELLS and sales_url.strip():
        sales = clean_link(sales_url, "sales_url")
    profile = None
    if mine:
        options = creators.editable_profiles(user)
        profile = options.filter(pk=profile_id).first() if profile_id else options.first()
        if profile is None:
            raise PublishRefused("invalid", "profile")
    refuse_duplicate(link.normalized)
    if not mine:
        refuse_removed(link.normalized)
    mode = Mode.OFFICIAL if mine else Mode.COMMUNITY
    with transaction.atomic():
        User.objects.select_for_update().get(pk=user.pk)  # two clicks never make two drafts
        drafts = managed(user).filter(submitted_by=user, status__in=EDITABLE)
        existing = drafts.filter(official_url_normalized=link.normalized, publication_mode=mode).first()
        if existing is not None:
            return existing, False
        if drafts.count() >= MAX_DRAFTS:
            raise PublishRefused("too_many_drafts")
        product = Product(
            publication_mode=mode,
            submitted_by=user,
            creator=profile,
            managed_by=profile,
            money_intent=money if mine else "",
            format=links.suggest_format(link),
            name=links.suggest_name(link)[:NAME_MAX],
            proof_code=f"vg-{secrets.token_hex(10)}",
        )
        set_link(product, link)
        product.save()
        ProductTranslation.objects.create(product=product, language=language, is_original=True)
        save_link(product, Role.PRIMARY, link)
        if sales is not None:
            save_link(product, Role.SALES, sales)
        audit.record(
            "product.started",
            target_type=TARGET,
            target_id=product.pk,
            actor_id=user.pk,
            data={"mode": mode.value},
        )
    # Outside the transaction: the other site may be slow. GitHub projects are read by `sources`.
    if links.github_repository(link) is None and allow_check(user):
        page = check_link(product)
        if page is not None:
            product.name = links.suggest_name(link, page.text)[:NAME_MAX]
            Product.objects.filter(pk=product.pk).update(name=product.name)
    return product, True


def source_addresses(source: integrations.SourceSnapshot) -> set[str]:
    """The project and the site it announces: only these links keep the facts from GitHub."""
    found = (links.parse(source.data.get(key) or "") for key in ("url", "homepage"))
    return {link.normalized for link in found if link is not None}


def set_link(product: Product, link: links.Link) -> None:
    if product.source is not None and link.normalized not in source_addresses(product.source):
        product.source = None
    product.official_url = link.url
    product.official_url_normalized = link.normalized
    product.official_host = link.host
    product.link_ok = None
    product.link_checked_at = None
    # A new link needs its own proof, unless this profile already proved that address.
    proven = product.creator is not None and creators.has_verified(product.creator, link.normalized)
    method = Method.REPO_FILE if link.kind in links.REPOSITORIES else Method.SITE_CODE
    product.proof_method = method if proven else Method.NONE
    product.proof_status = Proof.VERIFIED if proven else Proof.NONE
    product.proof_verified_at = timezone.now() if proven else None
    product.proof_note = ""


def save_link(product: Product, role: str, link: links.Link) -> None:
    DistributionLink.objects.create(product=product, role=role, kind=link.kind, url=link.url)


def check_link(product: Product) -> integrations.Page | None:
    """Does the main link open? Only information for the person and the team, never a block:
    some stores refuse every automatic visit."""
    try:
        page = integrations.fetch(product.official_url)
    except integrations.FetchRefused:
        page = None
    ok = page is not None and page.status < 400
    now = timezone.now()
    Product.objects.filter(pk=product.pk, official_url=product.official_url).update(
        link_ok=ok, link_checked_at=now
    )
    product.link_ok, product.link_checked_at = ok, now
    return page if ok else None


# --- Draft -------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class DraftChanges:
    link: str
    name: str = ""
    format: str = ""
    tagline: str = ""
    description: str = ""
    language: str = "en"
    stage: str = Product.Stage.LAUNCHED
    price_model: str = Product.Price.UNKNOWN
    macros: str = Tri.UNKNOWN
    credit: str = ""
    money: str = ""
    sales_url: str = ""
    extra_links: tuple[str, ...] = ()
    platforms: tuple[str, ...] = ()
    content_languages: tuple[str, ...] = ()
    tri: dict[str, str] = field(default_factory=dict)
    needs: tuple[str, ...] = ()
    need_other: str = ""


def clean_line(value: str, limit: int, name: str) -> str:
    text = " ".join(value.split())
    if len(text) > limit:
        raise PublishRefused("too_long", name)
    return text


def _choice(value: str, allowed: Iterable[str], name: str) -> str:
    if value not in allowed:
        raise PublishRefused("invalid", name)
    return value


def editable(product: Product, actor: User) -> Product:
    """Lock the row and confirm this person may change it now."""
    fresh = Product.objects.select_for_update().filter(pk=product.pk).first()
    if fresh is None or not managed(actor).filter(pk=product.pk).exists():
        raise PublishRefused("forbidden")
    if fresh.status not in EDITABLE:
        raise PublishRefused("locked")
    if contest_state(fresh) == "contested":  # the team is reading exactly this version
        raise PublishRefused("contested")
    return fresh


def clean_needs(product: Product, fmt: str, values: tuple[str, ...], other: str) -> tuple[list[Need], str]:
    try:
        return needs.clean(product, fmt, values, other)
    except needs.NeedRefused as error:
        raise PublishRefused(error.code, error.field) from error


def move_link(product: Product, link: links.Link) -> None:
    """Change the main link of a live community page (the team corrects it)."""
    if link.url == product.official_url:
        return
    if link.normalized != product.official_url_normalized:
        refuse_duplicate(link.normalized, besides=product)
    set_link(product, link)
    product.links.filter(role=Role.PRIMARY).delete()
    save_link(product, Role.PRIMARY, link)


@transaction.atomic
def save_draft(product: Product, changes: DraftChanges, *, actor: User) -> Product:
    """Saves what is there; what is missing only matters when sending for review."""
    product = editable(product, actor)
    official = product.publication_mode == Mode.OFFICIAL
    link = clean_link(changes.link, "link")
    if link.normalized != product.official_url_normalized:
        refuse_duplicate(link.normalized, besides=product)
        set_link(product, link)
    elif link.url != product.official_url:
        product.official_url = link.url
        product.link_ok = product.link_checked_at = None
    product.imported = []  # the person has seen them
    product.name = clean_line(changes.name, NAME_MAX, "name")
    product.format = _choice(changes.format, ["", *Product.Format.values], "format")
    product.stage = _choice(changes.stage, Product.Stage.values, "stage")
    product.price_model = _choice(changes.price_model, Product.Price.values, "price_model")
    product.creator_credit = "" if official else clean_line(changes.credit, 60, "credit")
    product.platforms = [key for key in PLATFORMS if key in changes.platforms]
    product.content_languages = [key for key in CONTENT_LANGUAGES if key in changes.content_languages]
    for name in TRI_FIELDS:
        setattr(product, name, _choice(changes.tri.get(name, Tri.UNKNOWN), Tri.values, name))
    product.format_attrs = (
        {"contains_macros": _choice(changes.macros, Tri.values, "macros")}
        if product.format == Product.Format.FILE
        else {}
    )
    product.money_intent = _choice(changes.money, Product.Money.values, "money") if official else ""
    helps, product.need_other = clean_needs(product, product.format, changes.needs, changes.need_other)
    tagline = clean_line(changes.tagline, TAGLINE_MAX, "tagline")
    description = changes.description.replace("\r\n", "\n").strip()
    if len(description) > DESCRIPTION_MAX:
        raise PublishRefused("too_long", "description")
    new_links: list[tuple[str, links.Link]] = [(Role.PRIMARY, link)]
    if product.money_intent == Product.Money.SELLS and changes.sales_url.strip():
        new_links.append((Role.SALES, clean_link(changes.sales_url, "sales_url")))
    extras = [url for url in changes.extra_links if url.strip()]
    if len(extras) > MAX_EXTRA_LINKS:
        raise PublishRefused("too_many_links", "extra_links")
    new_links += [(Role.EXTRA, clean_link(url, "extra_links")) for url in extras]
    product.save()
    needs.store(product, helps)
    ProductTranslation.objects.update_or_create(
        product=product,
        is_original=True,
        defaults={"language": changes.language, "tagline": tagline, "description": description},
    )
    product.links.all().delete()
    for role, item in new_links:
        save_link(product, role, item)
    return Product.objects.get(pk=product.pk)


def clean_cover(upload: File[Any] | IO[bytes], fmt: str) -> bytes:
    """Books keep the whole cover; everything else is cropped to the card shape."""
    try:
        return images.to_webp(
            upload,
            COVER_SIZE,
            crop=fmt != Product.Format.BOOK,
            max_bytes=COVER_MAX_BYTES,
            max_pixels=COVER_MAX_PIXELS,
        )
    except images.ImageRefused as error:
        raise PublishRefused(f"image_{error.code}", "cover") from error


def _delete_media(product: Product) -> None:
    for media in product.media.all():
        storage, name = media.file.storage, str(media.file.name)
        media.delete()
        transaction.on_commit(partial(storage.delete, name))


@transaction.atomic
def set_cover(product: Product, image: bytes | None, *, actor: User) -> None:
    """`image` comes from `clean_cover`; None goes back to the generated cover."""
    product = editable(product, actor)
    if product.publication_mode != Mode.OFFICIAL:
        raise PublishRefused("community_cover", "cover")
    _delete_media(product)
    if image is not None:
        media = ProductMedia(product=product, position=0)
        media.file.save(f"{uuid.uuid4().hex}.webp", ContentFile(image), save=False)
        media.save()


@transaction.atomic
def delete_draft(product: Product, *, actor: User) -> None:
    product = editable(product, actor)
    pk = product.pk
    _erase(product)
    audit.record("product.draft_deleted", target_type=TARGET, target_id=pk, actor_id=actor.pk)


def _erase(product: Product) -> None:
    creator = product.creator
    _delete_media(product)
    product.delete()
    if creator is not None and creator.kind == creator.Kind.UNCLAIMED:
        creators.delete_unclaimed(creator.pk)


@transaction.atomic
def set_money(product: Product, money: str, *, actor: User) -> None:
    """The private answer can change at any time; the public sales link only through a review."""
    if not managed(actor).filter(pk=product.pk).exists():
        raise PublishRefused("forbidden")
    product = Product.objects.select_for_update().get(pk=product.pk)
    if (
        product.publication_mode != Mode.OFFICIAL
        or product.money_intent == Product.Money.SELLS
        or money not in (Product.Money.WANTS, Product.Money.SHOWCASE)
    ):
        raise PublishRefused("invalid", "money")
    product.money_intent = money
    product.save(update_fields=["money_intent", "updated_at"])


# --- What is missing -----------------------------------------------------------------------------------


@dataclass(frozen=True)
class Task:
    key: str
    done: bool


def checklist(product: Product) -> list[Task]:
    """The tasks shown beside the draft (D-049). All done = it can be sent."""
    text = original(product)
    tasks = [
        Task("link", bool(product.official_url)),
        Task("name", bool(product.name)),
        Task("format", bool(product.format)),
        Task("needs", bool(needs.answers(product))),
        Task("tagline", bool(text.tagline)),
        Task("description", len(text.description) >= DESCRIPTION_MIN),
    ]
    if product.format == Product.Format.FILE:
        answer = product.format_attrs.get("contains_macros", Tri.UNKNOWN)
        tasks.append(Task("macros", answer in (Tri.YES, Tri.NO)))
    if product.publication_mode == Mode.OFFICIAL:
        if product.money_intent == Product.Money.SELLS:
            tasks.append(Task("sales_url", link_of(product, Role.SALES) is not None))
        tasks.append(Task("profile", creators.is_complete(product.creator)))
    return tasks


# --- Proof that it is yours (RF-PUB-01) ----------------------------------------------------------------


def proof_methods(product: Product) -> list[str]:
    """Ways to earn the Verified badge (optional, D-086): the suggested one first.
    Without any, a person checks during the review, as for every creation."""
    link = links.parse(product.official_url)
    github: list[str] = [Method.GITHUB] if github_connect.enabled() and _github_fits(link) else []
    first: list[str] = []
    if link is not None and links.repository_file(link, PROOF_FILE):
        if product.link_ok is False:  # private or gone: only "Connect with GitHub" can see it
            return github
        first = [Method.REPO_FILE]
    elif link is not None and link.kind not in links.STORES | links.REPOSITORIES:
        first = [Method.SITE_CODE]
    return [*github, *first, Method.PAGE_CODE]


def _github_fits(link: links.Link | None) -> bool:
    """A project on GitHub, or a site whose project on GitHub points to it."""
    if link is None:
        return False
    return links.github_repository(link) is not None or link.kind not in links.STORES | links.REPOSITORIES


def github_project_for(product: Product, pasted: str) -> str:
    """owner/name of the project to look for: the link itself, or the one pasted for a site."""
    link = links.parse(product.official_url)
    if link is not None and (own := links.github_repository(link)) is not None:
        return "/".join(own)
    other = links.parse(pasted) if pasted.strip() else None
    found = links.github_repository(other) if other is not None else None
    if found is None:
        raise PublishRefused("github_project", "repo")
    return "/".join(found)


def prove_with_github(
    product: Product, project: str, access: github_connect.Access, *, actor: User
) -> Product:
    """The person runs the project (D-086). A project link is proven at once; a site is proven
    when the project's "Website" points to it, and the reviewer confirms it."""
    found = access.projects.get(project.lower())
    if found is None:
        raise PublishRefused("github_not_installed", "proof")
    if not found.runs_it:
        raise PublishRefused("github_not_admin", "proof")
    with transaction.atomic():
        fresh = _provable(product, actor)
        link = links.parse(fresh.official_url)
        if link is None or Method.GITHUB not in proof_methods(fresh):
            raise PublishRefused("invalid", "proof")
        is_project = links.github_repository(link) is not None
        if is_project:
            if "/".join(links.github_repository(link) or ()) != project.lower():
                raise PublishRefused("proof_not_found", "proof")  # link changed in another tab
        else:
            home = links.parse(found.homepage) if found.homepage else None
            if home is None or home.host != link.host:
                raise PublishRefused("github_no_website", "proof")
        fresh.proof_method = Method.GITHUB
        fresh.proof_status = Proof.VERIFIED if is_project else Proof.AWAITING
        fresh.proof_verified_at = timezone.now() if is_project else None
        # For the reviewer; same in every language.
        fresh.proof_note = "" if is_project else f"GitHub: @{access.login} → {project} · Website: {link.host}"
        fresh.save()
        if is_project and fresh.creator is not None:
            creators.mark_verified(fresh.creator, link.normalized, method="github", token=access.login)
        audit.record(
            "product.proven" if is_project else "product.proof_asked",
            target_type=TARGET,
            target_id=fresh.pk,
            actor_id=actor.pk,
            data={"method": "github", "project": project, "login": access.login},
        )
    return fresh


def has_badge(product: Product) -> bool:
    """Verified: proven by a code or a file, not only by the review."""
    return product.proof_status == Proof.VERIFIED and product.proof_method not in (Method.NONE, Method.MANUAL)


def _find_code(attempts: list[tuple[str, str]], found: Callable[[str], bool], missing: str) -> str:
    """Open each address until one has the code. Returns what it proves, or raises the reason."""
    problem = "proof_not_found"
    for url, target in attempts:
        try:
            page = integrations.fetch(url, same_site=True)
        except integrations.FetchRefused as error:
            problem = "proof_other_site" if error.code == "other_site" else "proof_unreachable"
            continue
        if page.status < 400 and found(page.text):
            return target
        problem = "proof_not_found" if page.status < 400 else missing
    raise PublishRefused(problem, "proof")


def _site_target(link: links.Link, code: str) -> str:
    """The home page proves the whole host; a page proves only itself."""
    scheme, _sep, rest = link.url.partition("://")
    root = f"{scheme}://{re.split(r'[/?#]', rest, maxsplit=1)[0]}/"
    return _find_code(
        [(root, link.host), (link.url, link.normalized)],
        lambda text: links.has_site_code(text, code),
        "proof_unreachable",
    )


def _proof_target(product: Product, method: str) -> str:
    """Open the page and return what the code proves (host + path), or raise with the reason."""
    link = links.parse(product.official_url)
    if link is None:
        raise PublishRefused("invalid_link", "proof")
    if method == Method.REPO_FILE:
        try:
            return _find_code(
                [(links.repository_file(link, PROOF_FILE), link.normalized)],
                lambda text: product.proof_code in text.split(),
                "proof_file_missing",
            )
        except PublishRefused as error:
            if error.code == "proof_not_found":  # the file is there, without the code
                raise PublishRefused("proof_file_missing", "proof") from error
            raise
    return _site_target(link, product.proof_code)


class _Sites:
    """The "Verify" next to the links of a profile: same code, same limits."""

    def address(self, url: str) -> str:
        link = links.parse(url)
        return link.normalized if link is not None and link.kind == "website" else ""

    def check(self, url: str, code: str, user: User) -> str:
        link = links.parse(url)
        if link is None:
            raise creators.ProfileRefused("invalid_link")
        if not allow_check(user):
            raise creators.ProfileRefused("slow_down")
        try:
            return _site_target(link, code)
        except PublishRefused as error:
            raise creators.ProfileRefused(error.code) from error


def _provable(product: Product, actor: User) -> Product:
    fresh = editable(product, actor)
    if fresh.publication_mode != Mode.OFFICIAL or fresh.creator is None:
        raise PublishRefused("invalid", "proof")
    return fresh


def check_proof(product: Product, method: str, *, actor: User) -> Product:
    """Automatic proofs: code in the page header, or file in the repository."""
    if method not in (Method.SITE_CODE, Method.REPO_FILE) or method not in proof_methods(product):
        raise PublishRefused("invalid", "proof")
    with transaction.atomic():
        product = _provable(product, actor)
    if not allow_check(actor):
        raise PublishRefused("slow_down", "proof")
    target = _proof_target(product, method)  # outside the transaction: the site may be slow
    with transaction.atomic():
        fresh = _provable(product, actor)
        if fresh.official_url != product.official_url or fresh.creator is None:
            raise PublishRefused("proof_not_found", "proof")  # link changed in another tab
        fresh.proof_method = method
        fresh.proof_status = Proof.VERIFIED
        fresh.proof_verified_at = timezone.now()
        fresh.proof_note = ""
        fresh.save()
        creators.mark_verified(
            fresh.creator,
            target,
            method="file" if method == Method.REPO_FILE else "meta_tag",
            token=fresh.proof_code,
        )
        audit.record(
            "product.proven",
            target_type=TARGET,
            target_id=fresh.pk,
            actor_id=actor.pk,
            data={"method": str(method)},
        )
    return fresh


@transaction.atomic
def ask_proof_review(product: Product, method: str, note: str, *, actor: User) -> Product:
    """Proofs a person checks: code in the page text, or an explanation."""
    fresh = _provable(product, actor)
    if method not in (Method.PAGE_CODE, Method.MANUAL) or method not in proof_methods(fresh):
        raise PublishRefused("invalid", "proof")
    note = note.strip()
    if len(note) > NOTE_MAX:
        raise PublishRefused("too_long", "note")
    if method == Method.MANUAL and len(note) < 20:
        raise PublishRefused("note_short", "note")
    fresh.proof_method = method
    fresh.proof_status = Proof.AWAITING
    fresh.proof_verified_at = None
    fresh.proof_note = note
    fresh.save()
    return fresh


# --- Review ----------------------------------------------------------------------------------------------


def _free_slug(name: str) -> str:
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    base = "-".join(re.findall(r"[a-z0-9]+", plain))[:70].strip("-") or "creation"
    taken = set(Product.objects.filter(slug__startswith=base).values_list("slug", flat=True))
    if base not in taken:
        return base
    return next(s for s in (f"{base}-{n}" for n in range(2, len(taken) + 3)) if s not in taken)


def submit(product: Product, *, actor: User) -> Product:
    admit_queued()  # who waits outside goes in first
    for _attempt in range(3):
        try:
            return _submit(product, actor=actor)
        except IntegrityError:  # same link or same address at the same moment
            refuse_duplicate(product.official_url_normalized, besides=product, source_id=product.source_id)
    raise PublishRefused("try_again")


@transaction.atomic
def _submit(product: Product, *, actor: User) -> Product:
    product = editable(product, actor)
    if not all(task.done for task in checklist(product)):
        raise PublishRefused("incomplete")
    refuse_duplicate(product.official_url_normalized, besides=product, source_id=product.source_id)
    if product.publication_mode == Mode.COMMUNITY:
        if not can_suggest(actor):
            raise PublishRefused("level")
        refuse_removed(product.official_url_normalized, product.source_id)
        credit = product.creator_credit or product.name
        if product.creator is None:
            product.creator = creators.create_unclaimed(credit)
        else:
            creators.rename_unclaimed(product.creator, credit)
    elif product.creator is None or product.creator.status != product.creator.Status.ACTIVE:
        raise PublishRefused("profile_inactive")
    product.slug = product.slug or _free_slug(product.name)
    product.submitted_at = timezone.now()
    waiting = Product.objects.filter(status=Status.QUEUED).exclude(pk=product.pk).exists()
    if waiting or not moderation.has_room():
        # Queue full (D-087): waits outside, in order of arrival, and goes in when there is room.
        product.status = Status.QUEUED
        product.review_case_id = None
        product.save()
    else:
        _open_review(product)
    audit.record("product.submitted", target_type=TARGET, target_id=product.pk, actor_id=actor.pk)
    return product


def _open_review(product: Product) -> None:
    # Verified creations are read first (D-086): the deadline orders the queue.
    first = timezone.now() + VERIFIED_FIRST if product.proof_status == Proof.VERIFIED else None
    case, _created = moderation.open_case(TARGET, product.pk, moderation.Case.Kind.PUBLICATION, due_at=first)
    product.status = Status.IN_REVIEW
    product.review_case_id = case.pk
    product.save()


def admit_queued() -> int:
    """Lets creations waiting outside into the queue, oldest first, while there is room."""
    admitted = 0
    while moderation.has_room():
        with transaction.atomic():
            waiting = Product.objects.select_for_update(skip_locked=True).filter(status=Status.QUEUED)
            product = waiting.order_by("submitted_at", "pk").first()
            if product is None:
                break
            _open_review(product)
            audit.record("product.admitted", target_type=TARGET, target_id=product.pk)
        admitted += 1
    return admitted


@transaction.atomic
def withdraw(product: Product, *, actor: User) -> Product:
    """Back to draft, to change something before the decision."""
    if not managed(actor).filter(pk=product.pk).exists():
        raise PublishRefused("forbidden")
    outside = Product.objects.select_for_update().filter(pk=product.pk, status=Status.QUEUED).first()
    if outside is not None:  # never entered the queue: nothing to close
        outside.status, outside.slug = Status.DRAFT, None
        outside.save(update_fields=["status", "slug", "updated_at"])
        return outside
    case_id = Product.objects.values_list("review_case_id", flat=True).get(pk=product.pk)
    # The case is locked before the product, the same order as a decision.
    if case_id is None or not moderation.withdraw(case_id, actor_id=actor.pk):
        raise PublishRefused("locked")
    product = Product.objects.select_for_update().get(pk=product.pk)
    if product.status != Status.IN_REVIEW:
        raise PublishRefused("locked")
    product.status = Status.DRAFT
    product.slug = None  # the name, and so the address, may still change
    product.review_case_id = None
    product.save(update_fields=["status", "slug", "review_case_id", "updated_at"])
    audit.record("product.withdrawn", target_type=TARGET, target_id=product.pk, actor_id=actor.pk)
    return product


def review_case(product: Product) -> moderation.Case | None:
    if product.review_case_id is None:
        return None
    return moderation.Case.objects.filter(pk=product.review_case_id).first()


def removal_case(product: Product) -> moderation.Case | None:
    """The request behind a page that was taken down."""
    if product.status != Status.REMOVED:
        return None
    kind = moderation.Case.Kind.REMOVAL
    cases = moderation.Case.objects.filter(target_type=TARGET, target_id=product.pk, kind=kind)
    return cases.exclude(decision="").order_by("-decided_at", "-pk").first()


def contest_state(product: Product) -> str:
    """'' (nothing to contest), 'can_contest', 'contested' (waiting) or 'final'."""
    if product.status == Status.REMOVED:
        case = removal_case(product)
        if case is None:
            return ""
        if case.decision != moderation.Case.Decision.APPROVE:
            return "final"  # removed by the requester's contest: that was already the second look
        case_id = case.pk
    elif product.status == Status.REJECTED and product.review_case_id is not None:
        case_id = product.review_case_id
    else:
        return ""
    appeal = moderation.Case.objects.filter(appeal_of_id=case_id).first()
    if appeal is None:
        return "can_contest"
    done = (moderation.Case.Status.DECIDED, moderation.Case.Status.CLOSED)
    return "final" if appeal.status in done else "contested"


@transaction.atomic
def contest(product: Product, text: str, *, actor: User) -> None:
    if product.status == Status.REMOVED:
        _contest_removal(product, text, actor=actor)
        return
    product = editable(product, actor)
    case = review_case(product)
    if case is None or contest_state(product) != "can_contest":
        raise PublishRefused("nothing_to_contest")
    if not all(task.done for task in checklist(product)):
        raise PublishRefused("incomplete")
    if not text.strip():
        raise PublishRefused("required", "text")
    moderation.appeal(case, reporter_id=actor.pk, text=text.strip()[:2000])


def _contest_removal(product: Product, text: str, *, actor: User) -> None:
    if not managed(actor).filter(pk=product.pk).exists():
        raise PublishRefused("forbidden")
    case = removal_case(product)
    if case is None or contest_state(product) != "can_contest":
        raise PublishRefused("nothing_to_contest")
    if not text.strip():
        raise PublishRefused("required", "text")
    try:
        moderation.appeal(case, reporter_id=actor.pk, text=text.strip()[:2000])
    except moderation.ModerationRefused as error:  # two clicks at the same time
        raise PublishRefused("nothing_to_contest") from error


def _expected(product: Product, case: moderation.Case) -> bool:
    """The case is about the creation as it is now (not withdrawn or sent again since)."""
    if case.kind == moderation.Case.Kind.PUBLICATION:
        return product.status == Status.IN_REVIEW and product.review_case_id == case.pk
    return (
        case.kind == moderation.Case.Kind.DISPUTE
        and product.status == Status.REJECTED
        and product.review_case_id == case.appeal_of_id
    )


def check_judge(product: Product, case: moderation.Case) -> User:
    """Nobody decides about something of their own, except the super admin."""
    judge = User.objects.filter(pk=case.decided_by_id or 0).first()
    if judge is None or (not judge.is_superuser and is_own(judge, product)):
        raise moderation.ModerationRefused("own_item")
    return judge


def apply_publication(case: moderation.Case) -> None:
    """Decisions about publishing; runs inside the decision's transaction (`requests.install`)."""
    refused, decision = moderation.ModerationRefused, moderation.Case.Decision
    product = Product.objects.select_for_update().filter(pk=case.target_id).first()
    if product is None or not _expected(product, case):
        raise refused("changed")
    check_judge(product, case)
    if case.decision == decision.APPROVE:
        twin = live_with(product.official_url_normalized, besides=product, source_id=product.source_id)
        if twin is not None:
            raise refused("duplicate")
        product.status = Status.PUBLISHED
        product.published_at = product.published_at or timezone.now()
        if product.publication_mode == Mode.OFFICIAL and product.proof_status != Proof.VERIFIED:
            # The reviewer confirmed that it is theirs: a proof, though not the badge without a code.
            product.proof_method = product.proof_method or Method.MANUAL
            product.proof_status = Proof.VERIFIED
            product.proof_verified_at = timezone.now()
    elif case.decision == decision.REJECT:
        product.status = Status.REJECTED
    else:
        raise refused("invalid")
    product.save()
    published = product.status == Status.PUBLISHED
    audit.record(
        "product.published" if published else "product.rejected",
        target_type=TARGET,
        target_id=product.pk,
        actor_id=case.decided_by_id,
        data={"case_id": case.pk},
    )
    author = product.submitted_by
    if author is not None and author.is_active:
        send_email(
            "catalog/published" if published else "catalog/needs_changes",
            author.email,
            author.ui_language,
            {"product_id": product.pk, "case_id": case.pk},
            user_id=author.pk,
        )


@transaction.atomic
def set_featured(product: Product, on: bool, *, actor_id: int) -> None:
    """The team chooses the highlight of Explore (D-088): only one at a time."""
    product = public().select_for_update().get(pk=product.pk)
    Product.objects.exclude(featured_at=None).update(featured_at=None)
    if on:
        product.featured_at = timezone.now()
        product.save(update_fields=["featured_at"])
    audit.record(
        "product.featured" if on else "product.unfeatured",
        target_type=TARGET,
        target_id=product.pk,
        actor_id=actor_id,
    )


PICK_DAYS = 7  # a discovery of the week stays in the showcase for a week


def picked() -> QuerySet[Product]:
    """Discoveries of the week still in their week, newest choice first."""
    since = timezone.now() - timedelta(days=PICK_DAYS)
    return public().filter(picked_at__gte=since).order_by("-picked_at", "-pk")


@transaction.atomic
def set_picked(product: Product, on: bool, *, actor_id: int) -> None:
    """The team chooses the discoveries of the week (D-088); several at a time."""
    product = public().select_for_update().get(pk=product.pk)
    product.picked_at = timezone.now() if on else None
    product.save(update_fields=["picked_at"])
    audit.record(
        "product.picked" if on else "product.unpicked",
        target_type=TARGET,
        target_id=product.pk,
        actor_id=actor_id,
    )


# --- Showcases (E-F4.5 part 2, D-088; rules in `shelves`) --------------------------------------------


@dataclass(frozen=True)
class Shelf:
    key: str
    title: str
    why: str  # the rule, in one line (docs/03-descoberta.md §0.3 item 5)
    cards: list[dict[str, Any]]


ShelfSource = Callable[[], list[Shelf]]
_shelf_sources: list[ShelfSource] = []


def register_shelves(source: ShelfSource) -> None:
    """Called from the AppConfig.ready of the app that computes the showcases of Explore (discovery)."""
    if source not in _shelf_sources:
        _shelf_sources.append(source)


def explore_shelves() -> list[Shelf]:
    return [shelf for source in _shelf_sources for shelf in source()]


def arrange(products: Iterable[Product], size: int) -> list[Product]:
    """At most 2 per creator; independents in 2 of every 3 positions when there are enough."""
    from apps.catalog import shelves

    return shelves.arrange(products, size)


def shelf_products(ids: list[int]) -> list[Product]:
    """A stored list, in its order, with what left the site skipped."""
    from apps.catalog import shelves

    return shelves.by_ids(ids)


def for_cards(products: QuerySet[Product]) -> QuerySet[Product]:
    return products.select_related("creator").prefetch_related("translations", "media")


# --- Recommendations seen from Explore (D-090) ------------------------------------------------------
# `engagement` holds them and may not be imported here: `discovery` installs these two functions.

RecommendedIds = Callable[[], Any]
MostRecommended = Callable[[int], list[tuple[int, int]]]
RecommendationCount = Callable[[], Any]
_recommended: list[tuple[RecommendedIds, MostRecommended, RecommendationCount]] = []


def register_recommendations(ids: RecommendedIds, top: MostRecommended, count: RecommendationCount) -> None:
    _recommended[:] = [(ids, top, count)]


def recommendation_count() -> Any | None:
    """Expression with the recommendations of each creation (D-095 "Most recommended" order)."""
    return _recommended[0][2]() if _recommended else None


def recommended_ids() -> Any | None:
    """Ids of the creations with a published recommendation (subquery), or None if not installed."""
    return _recommended[0][0]() if _recommended else None


def most_recommended(limit: int = 5) -> list[tuple[dict[str, Any], int]]:
    """(card, recommendations) of the creations the community recommends most."""
    if not _recommended:
        return []
    counts = _recommended[0][1](limit)
    found = {p.pk: p for p in for_cards(public().filter(pk__in=[pk for pk, _n in counts]))}
    return [(card(found[pk]), n) for pk, n in counts if pk in found]


# --- The creator's numbers (2026-12-28) -----------------------------------------------------------
# `events` counts them and may not be imported here: `discovery` installs the function.

Numbers = Callable[[list[int], int], dict[int, tuple[int, int]]]
_numbers: list[Numbers] = []
NUMBER_DAYS = 30


def register_numbers(source: Numbers) -> None:
    _numbers[:] = [source]


def numbers(product_ids: list[int]) -> dict[int, tuple[int, int]]:
    """(views, clicks on the main button) per creation in the last 30 days; empty if not installed."""
    return _numbers[0](product_ids, NUMBER_DAYS) if _numbers and product_ids else {}


# --- What other apps add to the public page of a creation (E-F4.8) --------------------------------

PageExtra = Callable[[Product], dict[str, Any]]
_page_extras: list[PageExtra] = []


def register_page_extra(extra: PageExtra) -> None:
    """Recommendations (engagement) and collections add their blocks without catalog importing them."""
    if extra not in _page_extras:
        _page_extras.append(extra)


def page_extras(product: Product) -> dict[str, Any]:
    found: dict[str, Any] = {}
    for extra in _page_extras:
        found |= extra(product)
    return found


def _host(url: str) -> str:
    link = links.parse(url)
    return link.host if link is not None else ""


def present_product(case: moderation.Case) -> moderation.Presentation | None:
    """What the moderation queue shows about a creation."""
    product = (
        Product.objects.select_related("creator", "source")
        .prefetch_related("links", "translations")
        .filter(pk=case.target_id)
        .first()
    )
    if product is None:
        return None
    fact, check = moderation.Fact, moderation.Check
    official = product.publication_mode == Mode.OFFICIAL
    text = original(product)
    facts = [
        fact(_("Type"), product.get_publication_mode_display()),
        fact(_("Format"), product.get_format_display()),
        fact(_("Helps with"), needs.names_of(product) or "—"),
        fact(_("Price"), product.get_price_model_display()),
        fact(_("Creator"), product.creator.display_name if product.creator else "—"),
        *(fact(link.get_role_display(), link.url, link.url) for link in product.links.all()),
    ]
    if product.source is not None:
        project = product.source.data["url"]
        facts.append(fact("GitHub", project.removeprefix("https://github.com/"), project))
    if "contains_macros" in product.format_attrs:
        macros = Tri(product.format_attrs["contains_macros"])
        facts.append(fact(_("Contains macros or scripts"), str(macros.label)))
    texts = [fact(_("One line"), text.tagline), fact(_("Description"), text.description)]
    awaiting = official and product.proof_status == Proof.AWAITING
    unproven = official and product.proof_status != Proof.VERIFIED
    if official:
        proof = f"{product.get_proof_method_display()} · {product.get_proof_status_display()}"
        if product.proof_method == Method.NONE:
            proof = _("No badge: check that it is theirs")
        facts.append(fact(_("Proof"), proof))
        if awaiting:
            facts.append(fact(_("Code to look for"), product.proof_code))
        if product.proof_note:
            texts.append(fact(_("How they explain that it is theirs"), product.proof_note))
    if case.appeal_of is not None and not moderation.is_request(case):
        reason = f"{case.appeal_of.get_decision_reason_display()}. {case.appeal_of.decision_note}"
        texts.append(fact(_("Why it was refused before"), reason))
    twin = public().filter(official_host=product.official_host).exclude(pk=product.pk).exists()
    checks = [
        check(_("Secure link (https)"), product.official_url.startswith("https://")),
        check(_("The link opens"), product.link_ok is True),
    ]
    if product.official_url_normalized == product.official_host:
        checks.append(check(_("No other creation from the same site"), not twin))
    if official:
        checks.append(check(_("Link proven"), product.proof_status == Proof.VERIFIED))
    hosts = [product.official_host, *(_host(link.url) for link in product.links.all())]
    hits = moderation.screen([product.name, text.tagline, text.description, product.creator_credit], hosts)
    checks.append(check(_("No blocked words or sites"), not hits))
    if hits:
        facts.append(fact(_("On the blocked list"), ", ".join(hits)))
    return moderation.Presentation(
        title=product.name,
        subtitle=text.tagline,
        sender=f"#{product.submitted_by_id}" if product.submitted_by_id else "",
        url=reverse("catalog:preview", args=[product.pk]),
        facts=facts,
        texts=texts,
        checks=checks,
        confirm=_("I checked that this creation really belongs to this person.") if unproven else "",
    )


# --- Account lifecycle (signals) --------------------------------------------------------------------------


@transaction.atomic
def release_account(user_id: int) -> None:
    """D-062: what was never published disappears; published creations stay as community pages with
    no owner, without the person's name, images, sales link or answers. Personal creations are
    always sent by the person, so `submitted_by` finds them all."""
    products = Product.objects.select_for_update(of=("self",)).filter(submitted_by_id=user_id)
    for product in products.select_related("creator").order_by("pk"):
        personal = product.creator is not None and product.creator.kind == product.creator.Kind.PERSONAL
        _release(product, OwnershipHistory.Reason.ACCOUNT_DELETED if personal else "")


def release_team(profile_id: int) -> None:
    """The team is closing (D-083): the same rule as a deleted account."""
    products = Product.objects.select_for_update(of=("self",)).filter(
        Q(creator_id=profile_id) | Q(managed_by_id=profile_id)
    )
    for product in products.select_related("creator").order_by("pk"):
        _release(product, OwnershipHistory.Reason.TEAM_CLOSED)


def _release(product: Product, reason: str) -> None:
    """`reason`: why the creation loses its owner; '' when only the sender goes away."""
    if product.review_case_id is not None:
        moderation.withdraw(product.review_case_id)
        appeal = moderation.Case.objects.filter(appeal_of_id=product.review_case_id).first()
        if appeal is not None:
            moderation.withdraw(appeal.pk)
    if product.published_at is None:
        _erase(product)
        return
    if reason:
        before, after = product.creator, creators.create_unclaimed(product.name)
        if before is not None:
            OwnershipHistory.objects.create(
                product=product, from_profile=before, to_profile=after, reason=reason
            )
        product.creator = after
        product.managed_by = None
        product.publication_mode = Mode.COMMUNITY
        product.money_intent = ""
        product.links.filter(role=Role.SALES).delete()
        _delete_media(product)
    product.submitted_by = None
    product.proof_note = ""
    product.save()


def export_products(user: User) -> dict[str, Any]:
    return {
        "creations": [
            {
                "id": product.pk,
                "name": product.name,
                "status": product.status,
                "mode": product.publication_mode,
                "format": product.format,
                "helps_with": needs.names_of(product),
                "tagline": original(product).tagline,
                "description": original(product).description,
                "links": [{"role": link.role, "url": link.url} for link in product.links.all()],
                "github_project": product.source.data["url"] if product.source else "",
                "cover": cover_url(product),
                "money_intent": product.money_intent,
                "creator_credit": product.creator_credit,
                "proof_method": product.proof_method,
                "proof_note": product.proof_note,
                "created_at": product.created_at.isoformat(),
                "published_at": product.published_at.isoformat() if product.published_at else None,
            }
            for product in managed(user)
            .select_related("source")
            .prefetch_related("translations", "links", "media")
        ]
    }


def install() -> None:
    """Called once from AppConfig.ready. Decisions are registered by `requests.install`."""
    creators.install_works(_Works())
    creators.install_sites(_Sites())
    moderation.register_room_listener(admit_queued)
