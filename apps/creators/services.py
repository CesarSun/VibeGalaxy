"""Public API of the `creators` app.

Other apps must call only functions defined here (docs/04a-esquema-logico.md §1).

E-F4.1 (D-079): personal profile per account, handle (`/@name`), profile editing,
self-declared classification, correction by moderation and contestation, directory listing
and the "Independent" filter (RF-CLS-01..03).
"""

from __future__ import annotations

import re
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import IO, Any, Protocol
from urllib.parse import urlsplit

from django.core.files.base import ContentFile, File
from django.db import IntegrityError, transaction
from django.db.models import Case, IntegerField, Q, QuerySet, Value, When
from django.dispatch import Signal
from django.urls import reverse
from django.utils import timezone
from django.utils.crypto import salted_hmac
from django.utils.translation import gettext as _

from apps.audit import services as audit
from apps.creators import photos
from apps.creators.models import (
    BIO_MAX,
    DISPLAY_NAME_MAX,
    HANDLE_MAX,
    LOCATION_MAX,
    MAX_LINKS,
    CreatorMembership,
    CreatorProfile,
    DomainVerification,
    HandleRedirect,
    TeamInvite,
)
from apps.identity.models import User
from apps.moderation import services as moderation

Profile = CreatorProfile
Classification = CreatorProfile.Classification

# "Independent" in filters and discovery (RF-CLS-03): "pending" counts as independent.
INDEPENDENT = (
    Classification.SOLO,
    Classification.INDIE_TEAM,
    Classification.OSS_COMMUNITY,
    Classification.PENDING,
)
DECLARABLE = (
    Classification.SOLO,
    Classification.INDIE_TEAM,
    Classification.STARTUP,
    Classification.OSS_COMMUNITY,
    Classification.ESTABLISHED,
)

# Sent before a team disappears, so its creations can be released. kwargs: profile_id
team_closing = Signal()

HANDLE_MIN = 3
_HANDLE_RE = re.compile(rf"^[a-z0-9_]{{{HANDLE_MIN},{HANDLE_MAX}}}$")
# Words that look official or collide with routes and system names (lower case, no "_").
RESERVED_HANDLES = frozenset(
    [
        "about",
        "access",
        "account",
        "accounts",
        "admin",
        "administrator",
        "api",
        "app",
        "apps",
        "assets",
        "auth",
        "billing",
        "blog",
        "book",
        "books",
        "collection",
        "collections",
        "contact",
        "creator",
        "creators",
        "design",
        "docs",
        "download",
        "explore",
        "feed",
        "file",
        "files",
        "game",
        "games",
        "go",
        "help",
        "home",
        "invite",
        "invites",
        "join",
        "legal",
        "login",
        "logout",
        "manage",
        "me",
        "media",
        "mod",
        "moderation",
        "moderator",
        "new",
        "news",
        "null",
        "official",
        "owner",
        "privacy",
        "profile",
        "profiles",
        "publish",
        "register",
        "root",
        "search",
        "security",
        "settings",
        "signin",
        "signup",
        "static",
        "staff",
        "status",
        "support",
        "system",
        "team",
        "terms",
        "undefined",
        "user",
        "users",
        "vibegalaxy",
        "welcome",
        "www",
    ]
)


class ProfileRefused(Exception):
    def __init__(self, code: str, field: str = "") -> None:
        super().__init__(code)
        self.code = code
        self.field = field


# --- Profiles ------------------------------------------------------------------------------------


def ensure_personal_profile(user: User) -> CreatorProfile:
    """The account's public profile, created with its owner membership if missing (D-057)."""
    profile = CreatorProfile.objects.filter(personal_user=user).first()
    if profile is not None:
        return profile
    with transaction.atomic():
        profile, created = CreatorProfile.objects.get_or_create(
            personal_user=user, defaults={"kind": CreatorProfile.Kind.PERSONAL}
        )
        if created:
            CreatorMembership.objects.create(user=user, profile=profile, role=CreatorMembership.Role.OWNER)
    return profile


def personal_profile(user: Any) -> CreatorProfile | None:
    if not isinstance(user, User) or not user.is_authenticated:
        return None
    return CreatorProfile.objects.filter(personal_user=user).first()


def is_complete(profile: CreatorProfile | None) -> bool:
    """Has a public address and a name: appears in lists (D-079)."""
    return bool(profile and profile.handle and profile.display_name)


def can_edit(user: Any, profile: CreatorProfile) -> bool:
    if not isinstance(user, User) or not user.is_authenticated or not user.is_active:
        return False
    return CreatorMembership.objects.filter(
        user=user, profile=profile, role__in=[CreatorMembership.Role.OWNER, CreatorMembership.Role.ADMIN]
    ).exists()


def belongs_to(user: User, profile: CreatorProfile) -> bool:
    """In any role: whoever is in a team never judges what is the team's."""
    return CreatorMembership.objects.filter(user=user, profile=profile).exists()


def visible() -> QuerySet[CreatorProfile]:
    """Profiles anyone may open: active, with an address and a name."""
    return CreatorProfile.objects.filter(status=CreatorProfile.Status.ACTIVE, handle__isnull=False).exclude(
        display_name=""
    )


def find_by_handle(handle: str) -> tuple[CreatorProfile | None, str | None]:
    """(profile, None) when `handle` is live; (None, current_handle) when it is an old address."""
    normalized = normalize_handle(handle)
    profile = visible().filter(handle__iexact=normalized).first()
    if profile is not None:
        return profile, None
    old = (
        HandleRedirect.objects.select_related("profile")
        .filter(old_handle__iexact=normalized, profile__in=visible())
        .first()
    )
    return None, (old.profile.handle if old else None)


def editable_profiles(user: Any) -> QuerySet[CreatorProfile]:
    """Active profiles this person may publish as: their own and the teams they manage."""
    if not isinstance(user, User) or not user.is_authenticated or not user.is_active:
        return CreatorProfile.objects.none()
    return CreatorProfile.objects.filter(
        status=CreatorProfile.Status.ACTIVE,
        memberships__user=user,
        memberships__role__in=[CreatorMembership.Role.OWNER, CreatorMembership.Role.ADMIN],
    ).order_by("kind", "pk")


class Works(Protocol):
    """The catalogue depends on this app, never the other way round, so it installs here what
    the profile pages need to know about creations."""

    def profiles_with_works(self) -> QuerySet[Any, Any]:
        """Ids of the profiles with something published (used as a subquery)."""

    def cards(self, profile_ids: list[int], limit: int | None) -> dict[int, list[dict[str, Any]]]:
        """Newest first, ready for the card components."""

    def summary(self, profile_ids: list[int]) -> dict[int, dict[str, Any]]:
        """Per profile: {"formats": [...], "count": n} of what is live."""

    def creators_making(self, fmt: str) -> QuerySet[Any, Any]:
        """Ids of profiles with live creations of a format ("many" = more than one)."""

    def recent_creators(self, limit: int = 200) -> list[int]:
        """Profiles by their latest publication, newest first."""


_works: Works | None = None


def install_works(works: Works) -> None:
    global _works
    _works = works


def works_of(profiles: list[CreatorProfile], limit: int | None = None) -> dict[int, list[dict[str, Any]]]:
    return _works.cards([p.pk for p in profiles], limit) if _works is not None and profiles else {}


ProfileExtra = Callable[[CreatorProfile], dict[str, Any]]
_profile_extras: list[ProfileExtra] = []


def register_profile_extra(extra: ProfileExtra) -> None:
    """Other apps add tabs to the public profile (recommendations) without creators importing them."""
    if extra not in _profile_extras:
        _profile_extras.append(extra)


def profile_extras(profile: CreatorProfile) -> dict[str, Any]:
    found: dict[str, Any] = {}
    for extra in _profile_extras:
        found |= extra(profile)
    return found


def set_featured_work(profile: CreatorProfile, work_id: int | None, *, actor: User) -> None:
    """The creation on top of the public profile (RF-ID-07); None = the newest."""
    if not can_edit(actor, profile):
        raise ProfileRefused("forbidden")
    if work_id is not None and work_id not in {w["id"] for w in works_of([profile]).get(profile.pk, [])}:
        raise ProfileRefused("invalid", "featured")
    profile.featured_work_id = work_id
    profile.save(update_fields=["featured_work_id", "updated_at"])


def set_contact(profile: CreatorProfile, *, by_email: bool, on_site: bool, actor: User) -> None:
    """How people may write through "Talk to the maker" (D-092): one switch per way."""
    if not can_edit(actor, profile):
        raise ProfileRefused("forbidden")
    profile.contact_by_email = by_email
    profile.contact_on_site = on_site
    profile.save(update_fields=["contact_by_email", "contact_on_site", "updated_at"])


def featured_and_rest(
    profile: CreatorProfile, works: list[dict[str, Any]]
) -> tuple[dict[str, Any] | None, list[Any]]:
    if not works:
        return None, []
    top = next((w for w in works if w.get("id") == profile.featured_work_id), works[0])
    return top, [w for w in works if w is not top]


# --- Creators without an account (community pages, D-062, D-064) ----------------------------------


def create_unclaimed(name: str) -> CreatorProfile:
    """Stands for whoever made a creation someone else published. It has no address, so it never
    shows up in lists, and it is never linked to a real person without their consent."""
    return CreatorProfile.objects.create(
        kind=CreatorProfile.Kind.UNCLAIMED, display_name=" ".join(name.split())[:DISPLAY_NAME_MAX]
    )


def rename_unclaimed(profile: CreatorProfile, name: str) -> None:
    CreatorProfile.objects.filter(pk=profile.pk, kind=CreatorProfile.Kind.UNCLAIMED).update(
        display_name=" ".join(name.split())[:DISPLAY_NAME_MAX]
    )


def delete_unclaimed(profile_id: int) -> None:
    CreatorProfile.objects.filter(pk=profile_id, kind=CreatorProfile.Kind.UNCLAIMED).delete()


# --- Verified addresses ----------------------------------------------------------------------------


def mark_verified(profile: CreatorProfile, target: str, *, method: str, token: str) -> None:
    if len(target) > 255:  # a cut address would prove more than was shown
        return
    DomainVerification.objects.update_or_create(
        profile=profile,
        target=target,
        defaults={
            "method": method,
            "token": token,
            "status": DomainVerification.Status.VERIFIED,
            "verified_at": timezone.now(),
        },
    )


def _covering(profile: CreatorProfile, address: str) -> list[DomainVerification]:
    """What proves `address` (host + path): itself, or something it is inside of.
    A proven page never proves its whole host, and a host never proves its subdomains."""
    proven = profile.domains.filter(status=DomainVerification.Status.VERIFIED).order_by("verified_at")
    return [d for d in proven if address == d.target or address.startswith((f"{d.target}/", f"{d.target}?"))]


def has_verified(profile: CreatorProfile, address: str) -> bool:
    return bool(_covering(profile, address))


class Sites(Protocol):
    """Opening outside pages belongs to the catalogue's proofs, installed here (see `Works`)."""

    def address(self, url: str) -> str:
        """Host + path to be proved, or '' when the address belongs to a platform."""

    def check(self, url: str, code: str, user: User) -> str:
        """Look for the code; returns what it proves or raises ProfileRefused."""


_sites: Sites | None = None


def install_sites(sites: Sites) -> None:
    global _sites
    _sites = sites


@dataclass(frozen=True)
class Site:
    url: str
    address: str
    code: str
    verified_at: datetime | None


def site_of(profile: CreatorProfile, url: str) -> Site | None:
    """A saved link that can be proved (D-081 item 6), or None: the address of a platform
    belongs to the platform."""
    address = _sites.address(url) if _sites is not None else ""
    if not address or url not in [link["url"] for link in profile.links]:
        return None
    # Always the same for this profile and host, so there is nothing to keep before the proof.
    host = re.split("[/?]", address, maxsplit=1)[0]
    digest = salted_hmac("creators.site", f"{profile.pk}:{host}", algorithm="sha256").hexdigest()
    proven = _covering(profile, address)
    return Site(url, address, f"vg-{digest[:20]}", proven[0].verified_at if proven else None)


def _editable_site(profile: CreatorProfile, url: str, actor: User) -> Site:
    if not can_edit(actor, profile):
        raise ProfileRefused("forbidden")
    if profile.status != CreatorProfile.Status.ACTIVE:
        raise ProfileRefused("inactive")
    site = site_of(profile, url)
    if site is None:
        raise ProfileRefused("invalid_link")
    return site


def verify_site(profile: CreatorProfile, url: str, *, actor: User) -> None:
    site = _editable_site(profile, url, actor)
    if _sites is None:
        raise ProfileRefused("invalid_link")
    target = _sites.check(site.url, site.code, actor)  # may be slow: never inside a transaction
    with transaction.atomic():
        profile = CreatorProfile.objects.select_for_update().get(pk=profile.pk)
        _editable_site(profile, url, actor)  # still theirs after the wait
        mark_verified(profile, target, method=DomainVerification.Method.META_TAG, token=site.code)
        audit.record("creator.site_verified", target_type=TARGET, target_id=profile.pk, actor_id=actor.pk)


@transaction.atomic
def remove_site_badge(profile: CreatorProfile, url: str, *, actor: User) -> None:
    site = _editable_site(profile, url, actor)
    for proven in _covering(profile, site.address):
        proven.delete()
    audit.record("creator.site_badge_removed", target_type=TARGET, target_id=profile.pk, actor_id=actor.pk)


# --- Handle ---------------------------------------------------------------------------------------


def normalize_handle(value: str) -> str:
    return value.strip().lstrip("@").lower()


def handle_problem(value: str, profile: CreatorProfile | None = None) -> str | None:
    """Why `value` cannot be this profile's address, or None. Codes: invalid, reserved, taken."""
    handle = normalize_handle(value)
    if not _HANDLE_RE.match(handle) or handle.strip("_") == "":
        return "invalid"
    if handle.replace("_", "") in RESERVED_HANDLES or handle in RESERVED_HANDLES:
        return "reserved"
    others = CreatorProfile.objects.filter(handle__iexact=handle)
    old = HandleRedirect.objects.filter(old_handle__iexact=handle)
    if profile is not None:
        others = others.exclude(pk=profile.pk)
        old = old.exclude(profile=profile)
    if others.exists() or old.exists():
        return "taken"
    return None


def suggest_handles(name: str, limit: int = 3) -> list[str]:
    """Free addresses built from the display name (never from the e-mail)."""
    import unicodedata

    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    words = re.findall(r"[a-z0-9]+", ascii_name)
    if not words:
        return []
    candidates = ["".join(words), "_".join(words), words[0]]
    if len(words) > 1:
        candidates.append(words[0] + words[-1][0])
    candidates += [f"{''.join(words)}{n}" for n in range(1, 10)]
    found: list[str] = []
    for candidate in candidates:
        candidate = candidate[:HANDLE_MAX]
        if candidate not in found and handle_problem(candidate) is None:
            found.append(candidate)
        if len(found) == limit:
            break
    return found


# --- Editing --------------------------------------------------------------------------------------

LINK_KINDS: dict[str, tuple[str, ...]] = {
    "github": ("github.com",),
    "gitlab": ("gitlab.com",),
    "itch": ("itch.io",),
    "gumroad": ("gumroad.com",),
    "amazon": ("amazon.com", "amazon.com.br", "amazon.es", "amazon.co.uk", "amazon.de", "amzn.to"),
    "play_store": ("play.google.com",),
    "app_store": ("apps.apple.com",),
    "steam": ("store.steampowered.com", "steamcommunity.com"),
    "youtube": ("youtube.com", "youtu.be"),
    "instagram": ("instagram.com",),
    "linkedin": ("linkedin.com",),
    "x": ("x.com", "twitter.com"),
    "bluesky": ("bsky.app",),
}
URL_MAX = 500


def _host(url: str) -> str:
    host = (urlsplit(url).hostname or "").lower()
    return host[4:] if host.startswith("www.") else host


def link_kind(url: str) -> str:
    host = _host(url)
    for kind, hosts in LINK_KINDS.items():
        if any(host == h or host.endswith("." + h) for h in hosts):
            return kind
    return "website"


def clean_links(urls: list[str]) -> list[dict[str, str]]:
    """http(s) only, with a real host, no credentials; at most MAX_LINKS, no repeats."""
    links: list[dict[str, str]] = []
    seen: set[str] = set()
    for raw in urls:
        url = raw.strip()
        if not url:
            continue
        if "://" not in url:
            url = "https://" + url
        parts = urlsplit(url)
        host = parts.hostname or ""
        if (
            len(url) > URL_MAX
            or parts.scheme not in ("http", "https")
            or "." not in host
            or parts.username
            or parts.password
            or any(ch.isspace() for ch in url)
        ):
            raise ProfileRefused("invalid_link", "links")
        if url.lower() in seen:
            continue
        seen.add(url.lower())
        links.append({"kind": link_kind(url), "url": url})
    if len(links) > MAX_LINKS:
        raise ProfileRefused("too_many_links", "links")
    return links


def link_label(link: dict[str, str]) -> str:
    """What the visitor reads: the host for websites, the platform name otherwise."""
    return LINK_LABELS.get(link.get("kind", ""), "") or _host(link.get("url", ""))


LINK_LABELS = {
    "github": "GitHub",
    "gitlab": "GitLab",
    "itch": "itch.io",
    "gumroad": "Gumroad",
    "amazon": "Amazon",
    "play_store": "Google Play",
    "app_store": "App Store",
    "steam": "Steam",
    "youtube": "YouTube",
    "instagram": "Instagram",
    "linkedin": "LinkedIn",
    "x": "X",
    "bluesky": "Bluesky",
}


def clean_text(value: str, limit: int, field: str, *, required: bool = False) -> str:
    text = " ".join(value.split())
    if required and not text:
        raise ProfileRefused("required", field)
    if len(text) > limit:
        raise ProfileRefused("too_long", field)
    return text


@dataclass(frozen=True)
class ProfileChanges:
    display_name: str
    handle: str
    bio: str = ""
    location: str = ""
    links: tuple[str, ...] = ()
    classification: str | None = None  # None = keep


def _set_handle(profile: CreatorProfile, value: str) -> None:
    handle = normalize_handle(value)
    if profile.handle and profile.handle.lower() == handle:
        profile.handle = handle
        return
    problem = handle_problem(handle, profile)
    if problem:
        raise ProfileRefused(problem, "handle")
    HandleRedirect.objects.filter(profile=profile, old_handle__iexact=handle).delete()  # taking it back
    if profile.handle:
        HandleRedirect.objects.create(profile=profile, old_handle=profile.handle)
    profile.handle = handle


def declarable(profile: CreatorProfile) -> tuple[Classification, ...]:
    """A team is never one person."""
    if profile.kind == CreatorProfile.Kind.TEAM:
        return tuple(c for c in DECLARABLE if c != Classification.SOLO)
    return DECLARABLE


def set_identity(profile: CreatorProfile, display_name: str, handle: str, *, actor: User) -> CreatorProfile:
    """Welcome step: name and address (D-079)."""
    return update_profile(
        profile,
        ProfileChanges(
            display_name=display_name,
            handle=handle,
            bio=profile.bio,
            location=profile.location,
            links=tuple(link["url"] for link in profile.links),
        ),
        actor=actor,
    )


def update_profile(
    profile: CreatorProfile, changes: ProfileChanges, *, actor: User, language: str = ""
) -> CreatorProfile:
    if not can_edit(actor, profile):
        raise ProfileRefused("forbidden")
    if profile.status != CreatorProfile.Status.ACTIVE:
        raise ProfileRefused("inactive")
    display_name = clean_text(changes.display_name, DISPLAY_NAME_MAX, "display_name", required=True)
    bio = clean_text(changes.bio, BIO_MAX, "bio")
    location = clean_text(changes.location, LOCATION_MAX, "location")
    links = clean_links(list(changes.links))
    classification = changes.classification
    if classification is not None and classification != profile.classification:
        if classification not in declarable(profile):
            raise ProfileRefused("invalid", "classification")
        if profile.classification_source == CreatorProfile.ClassificationSource.MODERATION:
            raise ProfileRefused("classification_locked", "classification")
    try:
        with transaction.atomic():
            profile = CreatorProfile.objects.select_for_update().get(pk=profile.pk)
            before = {"handle": profile.handle, "classification": profile.classification}
            _set_handle(profile, changes.handle)
            profile.display_name = display_name
            if bio != profile.bio:
                profile.bio_language = language or profile.bio_language
            profile.bio = bio
            profile.location = location
            profile.links = links
            if classification is not None and classification != profile.classification:
                profile.classification = classification
            profile.save()
    except IntegrityError as error:  # someone took the same address at the same time
        raise ProfileRefused("taken", "handle") from error
    # Only codes in the (append-only) audit log: the address itself is personal data.
    data: dict[str, Any] = {"handle_changed": before["handle"] != profile.handle}
    if before["classification"] != profile.classification:
        data["classification_from"] = before["classification"]
        data["classification_to"] = profile.classification
    audit.record(
        "creator.profile_updated",
        target_type="creator_profile",
        target_id=profile.pk,
        actor_id=actor.pk,
        data=data,
    )
    return profile


# --- Photo (D-080) --------------------------------------------------------------------------------


def clean_photo(upload: File[Any] | IO[bytes]) -> bytes:
    """Validate and process before saving anything, so a bad photo never half-saves the form."""
    try:
        return photos.process(upload)
    except photos.PhotoRefused as error:
        raise ProfileRefused(error.code, "photo") from error


def set_photo(profile: CreatorProfile, photo: bytes | None, *, actor: User) -> CreatorProfile:
    """`photo` comes from `clean_photo`; None removes the current one."""
    if not can_edit(actor, profile):
        raise ProfileRefused("forbidden")
    if profile.status != CreatorProfile.Status.ACTIVE:
        raise ProfileRefused("inactive")
    with transaction.atomic():
        profile = CreatorProfile.objects.select_for_update().get(pk=profile.pk)
        storage, old = profile.avatar.storage, profile.avatar.name
        if photo is None:
            profile.avatar = ""
        else:  # random name: says nothing about the person and never serves an old cached photo
            profile.avatar.save(f"{uuid.uuid4().hex}.webp", ContentFile(photo), save=False)
        profile.save(update_fields=["avatar"])
        audit.record(
            "creator.photo_changed" if photo is not None else "creator.photo_removed",
            target_type="creator_profile",
            target_id=profile.pk,
            actor_id=actor.pk,
        )
        if old:
            transaction.on_commit(lambda: storage.delete(old))
    return profile


# --- Classification by moderation (RF-CLS-02, D-079 item 7) ----------------------------------------

TARGET = "creator_profile"


def correct_classification(
    profile: CreatorProfile, classification: str, *, actor: User, note: str = ""
) -> CreatorProfile:
    """The team corrects a classification. Recorded as a decided moderation case, so the
    creator can contest it (appeal). While corrected, the creator cannot change it alone."""
    if classification not in Classification.values:
        raise ProfileRefused("invalid", "classification")
    if classification == profile.classification:
        raise ProfileRefused("unchanged", "classification")
    with transaction.atomic():
        case, _created = moderation.open_case(
            TARGET,
            profile.pk,
            moderation.Case.Kind.CORRECTION,
            checks={"field": "classification", "from": profile.classification, "to": classification},
        )
        moderation.decide(
            case,
            moderation.Case.Decision.APPROVE,
            moderation.Case.Reason.INCOMPLETE,
            actor_id=actor.pk,
            note=note,
        )
    profile.refresh_from_db()
    return profile


def _apply_decision(case: moderation.Case) -> None:
    """Moderation handler for profiles; runs inside the decision's transaction."""
    profile = CreatorProfile.objects.select_for_update().filter(pk=case.target_id).first()
    if profile is None:
        return
    approved = case.decision == moderation.Case.Decision.APPROVE
    if (
        case.kind == moderation.Case.Kind.CORRECTION
        and approved
        and case.checks.get("field") == "classification"
    ):
        profile.classification = str(case.checks["to"])
        profile.classification_source = CreatorProfile.ClassificationSource.MODERATION
        profile.classification_case_id = case.pk
        profile.save(
            update_fields=["classification", "classification_source", "classification_case_id", "updated_at"]
        )
    elif case.kind == moderation.Case.Kind.DISPUTE and approved and case.appeal_of is not None:
        judge = User.objects.filter(pk=case.decided_by_id or 0).first()
        if judge is not None and not judge.is_superuser and belongs_to(judge, profile):
            raise moderation.ModerationRefused("own_item")
        original = case.appeal_of
        if original.checks.get("field") == "classification" and profile.classification_case_id == original.pk:
            profile.classification = str(original.checks["from"])
            profile.classification_source = CreatorProfile.ClassificationSource.SELF
            profile.classification_case_id = None
            profile.save(
                update_fields=[
                    "classification",
                    "classification_source",
                    "classification_case_id",
                    "updated_at",
                ]
            )


def _present(case: moderation.Case) -> moderation.Presentation | None:
    """What the moderation queue shows about a contested classification."""
    profile = CreatorProfile.objects.filter(pk=case.target_id).first()
    if profile is None:
        return None
    original = case.appeal_of or case

    def label(key: str) -> str:
        return str(Classification(str(original.checks.get(key) or "pending")).label)

    return moderation.Presentation(
        title=f"@{profile.handle}" if profile.handle else profile.display_name or f"#{profile.pk}",
        subtitle=_("Contested classification"),
        url=reverse("creators_backoffice:profiles") + f"?id={profile.pk}",
        facts=[
            moderation.Fact(_("Declared by the creator"), label("from")),
            moderation.Fact(_("Corrected by moderation"), label("to")),
        ],
    )


def classification_case(profile: CreatorProfile) -> moderation.Case | None:
    if profile.classification_case_id is None:
        return None
    return moderation.Case.objects.filter(pk=profile.classification_case_id).first()


def contest_state(profile: CreatorProfile) -> str:
    """'' (nothing to contest), 'can_contest', 'contested' (appeal open) or 'final'."""
    case = classification_case(profile)
    if case is None:
        return ""
    appeal = moderation.Case.objects.filter(appeal_of=case).first()
    if appeal is None:
        return "can_contest"
    return (
        "contested"
        if appeal.status not in (moderation.Case.Status.DECIDED, moderation.Case.Status.CLOSED)
        else "final"
    )


def contest_classification(profile: CreatorProfile, text: str, *, actor: User) -> None:
    if not can_edit(actor, profile):
        raise ProfileRefused("forbidden")
    case = classification_case(profile)
    if case is None:
        raise ProfileRefused("nothing_to_contest")
    text = text.strip()
    if not text:
        raise ProfileRefused("required", "text")
    try:
        moderation.appeal(case, reporter_id=actor.pk, text=text[:2000])
    except moderation.ModerationRefused as error:
        raise ProfileRefused(error.code) from error


# --- Directory (aba Criadores) ----------------------------------------------------------------------

FILTERS = ("all", "independent", *DECLARABLE)
MAKES = ("software", "file", "game", "book", "many")  # what the person makes (D-090)
MIN_WITH_WORKS = 20


def directory(filter_key: str = "all", makes: str = "") -> QuerySet[CreatorProfile]:
    """Profiles with creations first, then independents (RF-CLS-03). The list is only completed
    with empty profiles while fewer than MIN_WITH_WORKS have something (D-057)."""
    profiles = visible()
    if makes in MAKES:
        profiles = profiles.filter(pk__in=_works.creators_making(makes)) if _works else profiles.none()
    if filter_key == "independent":
        profiles = profiles.filter(classification__in=INDEPENDENT)
    elif filter_key in DECLARABLE:
        profiles = profiles.filter(classification=filter_key)
    with_works = Q(pk__in=_works.profiles_with_works()) if _works is not None else Q(pk__in=[])
    if profiles.filter(with_works).count() >= MIN_WITH_WORKS:
        profiles = profiles.filter(with_works)
    return profiles.annotate(
        empty=Case(When(with_works, then=Value(0)), default=Value(1), output_field=IntegerField()),
        independent_first=Case(
            When(classification__in=INDEPENDENT, then=Value(0)), default=Value(1), output_field=IntegerField()
        ),
    ).order_by("empty", "independent_first", "-created_at", "pk")


def featured_creator() -> CreatorProfile | None:
    """Chosen by the team; otherwise the independent with the newest live creation (D-090)."""
    chosen = visible().exclude(featured_at=None).order_by("-featured_at").first()
    if chosen is not None or _works is None:
        return chosen
    recent = _works.recent_creators()
    found = {p.pk: p for p in visible().filter(pk__in=recent, classification__in=INDEPENDENT)}
    return next((found[pk] for pk in recent if pk in found), None)


@transaction.atomic
def set_featured_creator(profile: CreatorProfile, on: bool, note: str = "", *, actor_id: int) -> None:
    """Only one at a time, like the highlight of Explore."""
    CreatorProfile.objects.exclude(featured_at=None).update(featured_at=None)
    if on:
        profile.featured_at = timezone.now()
        profile.featured_note = " ".join(note.split())[:160]
        profile.save(update_fields=["featured_at", "featured_note", "updated_at"])
    audit.record(
        "creator.featured" if on else "creator.unfeatured",
        target_type=TARGET,
        target_id=profile.pk,
        actor_id=actor_id,
    )


def summaries(profiles: list[CreatorProfile]) -> dict[int, dict[str, Any]]:
    return _works.summary([p.pk for p in profiles]) if _works is not None and profiles else {}


def search(text: str, limit: int = 12) -> list[CreatorProfile]:
    """People for the search on Explore (D-051): every word in the name or the address,
    without accents and with small typos in the name."""
    profiles = visible()
    for word in text.split()[:6]:
        profiles = profiles.filter(
            Q(display_name__unaccent__icontains=word)
            | Q(handle__icontains=word)
            | Q(display_name__unaccent__trigram_word_similar=word)
        )
    return list(profiles.order_by("display_name", "pk")[:limit])


def cards(profiles: list[CreatorProfile]) -> list[dict[str, Any]]:
    """Data for the creator card (COMP-26), works first."""
    works = works_of(profiles, limit=3)
    made = summaries(profiles)
    return [
        {
            "url": reverse("creators:profile", args=[p.handle]),
            "name": p.display_name,
            "photo": p.avatar.url if p.avatar else "",
            "classification": p.classification,
            "summary": p.bio,
            "works": works.get(p.pk, []),
            "formats": made.get(p.pk, {}).get("formats", []),
            "count": made.get(p.pk, {}).get("count", 0),
        }
        for p in profiles
    ]


def independent_q(prefix: str = "") -> Q:
    """Filter for other apps (catalog, discovery): `Product.objects.filter(independent_q("creator__"))`."""
    return Q(**{f"{prefix}classification__in": INDEPENDENT})


# --- Account lifecycle (signals) ------------------------------------------------------------------


def anonymize_personal_profile(user_id: int) -> None:
    """docs/04a-esquema-logico.md §6: the profile stays (ids stay valid) but shows nothing."""
    profile = CreatorProfile.objects.select_for_update().filter(personal_user_id=user_id).first()
    CreatorMembership.objects.filter(user_id=user_id).delete()
    if profile is None:
        return
    profile.personal_user = None
    erase(profile)


def erase(profile: CreatorProfile) -> None:
    """Nothing left to read, and the address is free again."""
    if profile.avatar:
        profile.avatar.delete(save=False)
    HandleRedirect.objects.filter(profile=profile).delete()
    DomainVerification.objects.filter(profile=profile).delete()
    profile.handle = None
    profile.display_name = ""
    profile.bio = ""
    profile.location = ""
    profile.links = []
    profile.status = CreatorProfile.Status.ANONYMIZED
    profile.save()


def export_profiles(user: User) -> dict[str, Any]:
    profiles = CreatorProfile.objects.filter(memberships__user=user).order_by("pk")
    return {
        "creator_profiles": [
            {
                "id": profile.pk,
                "kind": profile.kind,
                "role": profile.memberships.get(user=user).role,
                "handle": profile.handle,
                "display_name": profile.display_name,
                "bio": profile.bio,
                "location": profile.location,
                "links": profile.links,
                "photo": profile.avatar.url if profile.avatar else "",
                "classification": profile.classification,
                "classification_source": profile.classification_source,
                "old_handles": list(profile.old_handles.values_list("old_handle", flat=True)),
                "created_at": profile.created_at.isoformat(),
            }
            for profile in profiles
        ],
        "team_invites": [
            {"team": invite.profile.handle, "role": invite.role, "status": invite.status}
            for invite in TeamInvite.objects.filter(user=user).select_related("profile").order_by("pk")
        ],
    }


def install() -> None:
    """Called once from AppConfig.ready."""
    moderation.register_handler(TARGET, _apply_decision)
    moderation.register_presenter(TARGET, _present)
