"""A draft that starts half done: facts of a public GitHub project (E-F4.3, D-085).

They only fill what is empty in the draft, marked "from GitHub" until the person saves. Nothing
is ever published by itself: the review stays the same.
"""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from django.db import IntegrityError, transaction
from django.db.models import QuerySet
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from apps.audit import services as audit
from apps.catalog import links, services
from apps.catalog.models import NAME_MAX, DistributionLink, Product, Tri
from apps.catalog.services import PublishRefused
from apps.identity.models import User
from apps.integrations import services as integrations
from apps.moderation import services as moderation

Status, Mode, Role = Product.Status, Product.Mode, DistributionLink.Role
Snapshot = integrations.SourceSnapshot
ACTIVE = timedelta(days=90)  # changed on GitHub since then: looked at every day
DAILY, WEEKLY = timedelta(hours=23), timedelta(days=7)
UNUSED = timedelta(days=30)
PER_RUN = 15  # each look may take two requests, and GitHub allows 60 an hour


def homepage(source: Snapshot) -> links.Link | None:
    """The site the project announces, when it is really a site and not GitHub again."""
    link = links.parse(source.data.get("homepage") or "")
    return link if link is not None and link.host != "github.com" else None


# --- Filling the draft -------------------------------------------------------------------------------


def begin(user: User, url: str, **answers: Any) -> tuple[Product, bool, str]:
    """Create the draft and fill it. The last value says why GitHub didn't help, if it didn't."""
    product, created = services.start(user, url, **answers)
    if not created:
        return product, False, ""
    try:
        return product, True, attach(product, actor=user)
    except PublishRefused:  # the project is already here under another name
        services.delete_draft(product, actor=user)
        raise


def attach(product: Product, *, actor: User) -> str:
    """Read the project behind the main link and fill the draft. Returns '' when it worked or
    there was nothing to read; otherwise the reason (not_found, limit, unreachable, slow_down)."""
    link = links.parse(product.official_url)
    repository = links.github_repository(link) if link is not None else None
    if repository is None:
        return ""
    if not services.allow_check(actor):
        return "slow_down"
    if product.source_id is not None:  # already read: only the address changed back
        services.check_link(product)
        return ""
    try:
        source = integrations.read_github(*repository)
    except integrations.GitHubRefused as error:
        services.check_link(product)
        return error.code
    services.refuse_duplicate(product.official_url_normalized, besides=product, source_id=source.pk)
    if product.publication_mode == Mode.COMMUNITY:
        services.refuse_removed(product.official_url_normalized, source.pk)
    if _fill(product, source, actor):
        services.check_link(product)
    return ""


@transaction.atomic
def _fill(product: Product, source: Snapshot, actor: User) -> bool:
    """True when the main link became the site of the project."""
    fresh = services.editable(product, actor)
    link = links.parse(fresh.official_url)
    if link is None or fresh.official_url != product.official_url:  # changed in another tab
        return False
    facts, filled = source.data, []
    fresh.source = source
    fresh.link_ok, fresh.link_checked_at = True, timezone.now()
    if fresh.name in ("", links.suggest_name(link)[:NAME_MAX]):
        # The name as written there: "Agenda-Facil", not the lowercase of the address.
        name = " ".join(facts["name"].replace("-", " ").replace("_", " ").split())[:NAME_MAX]
        fresh.name = name.capitalize() if name.islower() else name
        filled.append("name")
    if fresh.publication_mode == Mode.COMMUNITY and not fresh.creator_credit:
        fresh.creator_credit = facts["owner"][:60]
        filled.append("credit")
    if not fresh.platforms and facts["platforms"]:
        fresh.platforms = list(facts["platforms"])
        filled.append("platforms")
    if facts["license"] and fresh.open_source == Tri.UNKNOWN:
        fresh.open_source = Tri.YES
        filled.append("open_source")
    if facts["archived"] and fresh.stage == Product.Stage.LAUNCHED:
        fresh.stage = Product.Stage.ARCHIVED
        filled.append("stage")
    download = links.parse(f"{facts['url']}/releases/latest") if facts["downloads"] else None
    if download is not None and not fresh.links.filter(role=Role.EXTRA).exists():
        services.save_link(fresh, Role.EXTRA, download)
        filled.append("extra_links")
    site = homepage(source)
    # Several projects may announce the same site (a portfolio): then GitHub stays the address.
    moved = site is not None and services.live_with(site.normalized, besides=fresh) is None
    if site is not None and moved:
        _change_main(fresh, site)
        filled.append("link")
    fresh.imported = filled
    fresh.save()
    audit.record("product.imported", target_type=services.TARGET, target_id=fresh.pk, actor_id=actor.pk)
    product.refresh_from_db()
    return moved


def _change_main(product: Product, link: links.Link) -> None:
    services.set_link(product, link)
    product.links.filter(role=Role.PRIMARY).delete()
    services.save_link(product, Role.PRIMARY, link)


@transaction.atomic
def clear(product: Product, *, actor: User) -> None:
    """ "Start from scratch": takes back only what came from GitHub."""
    fresh = services.editable(product, actor)
    came, source = set(fresh.imported), fresh.source
    if source is None:
        return
    if "name" in came:
        fresh.name = ""
    if "credit" in came:
        fresh.creator_credit = ""
    if "platforms" in came:
        fresh.platforms = []
    if "open_source" in came:
        fresh.open_source = Tri.UNKNOWN
    if "stage" in came:
        fresh.stage = Product.Stage.LAUNCHED
    if "extra_links" in came:
        fresh.links.filter(role=Role.EXTRA).delete()
    repository = links.parse(source.data["url"])
    if "link" in came and repository is not None:
        _change_main(fresh, repository)
        fresh.link_ok, fresh.link_checked_at = True, timezone.now()
    fresh.source, fresh.imported = None, []
    fresh.save()


def link_options(product: Product) -> list[dict[str, str]]:
    """Where "Open" may lead when the project also has a site; empty = nothing to choose."""
    site = homepage(product.source) if product.source is not None else None
    if product.source is None or site is None:
        return []
    return [{"kind": "site", "url": site.url}, {"kind": "github", "url": product.source.data["url"]}]


# --- A whole profile ---------------------------------------------------------------------------------


def choices(owner: str, *, actor: User) -> list[dict[str, Any]]:
    """The public projects of a profile, to pick one. Never several at once."""
    if not services.allow_check(actor):
        raise PublishRefused("slow_down", "link")
    try:
        found = integrations.list_github(owner)
    except integrations.GitHubRefused as error:
        code = "github_profile" if error.code == "not_found" else "github_unavailable"
        raise PublishRefused(code, "link") from error
    if not found:
        raise PublishRefused("github_profile", "link")
    public = services.public()
    pages = dict(public.exclude(source=None).values_list("source__source_key", "slug"))
    by_link = dict(public.filter(official_host="github.com").values_list("official_url_normalized", "slug"))
    rows = []
    for item in found:
        link = links.parse(item.url)
        slug = pages.get(item.source_key) or (by_link.get(link.normalized) if link is not None else None)
        rows.append({"item": item, "slug": slug})
    return rows


# --- On the public page ------------------------------------------------------------------------------


def box(product: Product) -> dict[str, Any] | None:
    """The discreet frame at the end of the page. Nothing when the project left GitHub."""
    source = product.source
    if source is None or source.status == Snapshot.Status.GONE:
        return None
    return {
        "url": source.data["url"],
        "owner": source.data["owner"],
        "license": source.data["license"],
        "stars": source.data["stars"],
        "version": source.data["version"],
        "changed_at": parse_datetime(source.data["pushed_at"]),
        "checked_at": source.fetched_at,
    }


# --- Keeping it fresh (background job) -----------------------------------------------------------------


def _due() -> list[Snapshot]:
    now = timezone.now()
    used = Snapshot.objects.filter(products__status=Status.PUBLISHED, checked_at__lt=now - DAILY)
    ready = []
    for source in used.distinct().order_by("checked_at"):
        pushed = parse_datetime(source.data.get("pushed_at") or "")
        active = source.status == Snapshot.Status.OK and pushed is not None and pushed > now - ACTIVE
        if active or source.checked_at < now - WEEKLY:
            ready.append(source)
        if len(ready) == PER_RUN:
            break
    return ready


def refresh_due() -> int:
    """Every hour, a few: active projects once a day, quiet ones once a week."""
    done = 0
    for source in _due():
        before, status = dict(source.data), source.status
        try:
            after = integrations.refresh_github(source)
        except integrations.GitHubRefused:  # asked to slow down: the rest waits for the next run
            break
        done += 1
        for product in _published(after):
            if after.status == Snapshot.Status.GONE and status != Snapshot.Status.GONE:
                _tell_team(product, "gone")
            elif after.status == Snapshot.Status.OK:
                if after.data["owner_id"] != before["owner_id"]:
                    _tell_team(product, "owner")
                if after.data["url"] != before["url"]:
                    _follow(product, before["url"], after.data["url"])
    Snapshot.objects.filter(products=None, created_at__lt=timezone.now() - UNUSED).delete()
    return done


def _published(source: Snapshot) -> QuerySet[Product]:
    return Product.objects.filter(source=source, status=Status.PUBLISHED)


def _follow(product: Product, old: str, new: str) -> None:
    """The project got another name or owner: same project, same proof, new address."""
    before, after = links.parse(old), links.parse(new)
    if before is None or after is None or product.official_url_normalized != before.normalized:
        return
    try:
        with transaction.atomic():
            Product.objects.filter(pk=product.pk).update(
                official_url=after.url, official_url_normalized=after.normalized
            )
            product.links.filter(role=Role.PRIMARY).update(url=after.url)
            audit.record("product.link_followed", target_type=services.TARGET, target_id=product.pk)
    except IntegrityError:  # someone already published the new address
        _tell_team(product, "owner")


def _tell_team(product: Product, what: str) -> None:
    """Joins the queue as a correction to make; the page itself stays as it is."""
    moderation.open_case(
        services.TARGET, product.pk, moderation.Case.Kind.CORRECTION, checks={"source": what}
    )
