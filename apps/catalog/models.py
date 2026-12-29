"""Creations (docs/04a-esquema-logico.md §3.3, E-F4.2 part 1, D-081).

Categories, needs, tags, search vectors, edits of published pages (`ProductRevision`) and slug
redirects arrive with their own deliveries. State changes go only through `services`.
"""

from __future__ import annotations

from typing import ClassVar

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils.translation import pgettext_lazy

from apps.core.models import TimeStamped
from apps.creators.models import CreatorProfile
from apps.integrations.models import SourceSnapshot

NAME_MAX = 80
TAGLINE_MAX = 120
DESCRIPTION_MIN = 40
DESCRIPTION_MAX = 3000
NOTE_MAX = 1000
# Statuses in which a link belongs to one creation only (duplicates, RF-PUB-06).
NEED_NAME_MAX = 40
NEED_HINT_MAX = 120
NEED_OTHER_MAX = 60
LIVE_STATUSES = ("queued", "in_review", "published", "hidden")


class Tri(models.TextChoices):
    UNKNOWN = "unknown", _("I don't know")
    YES = "yes", _("Yes")
    NO = "no", _("No")
    NOT_APPLICABLE = "not_applicable", _("Does not apply")


class Product(TimeStamped):
    class Kind(models.TextChoices):
        PROJECT = "project", "Project"
        REFERENCE = "reference", "Reference"

    class Format(models.TextChoices):
        SOFTWARE = "software", _("App or website")
        FILE = "file", _("Spreadsheet or file")
        GAME = "game", _("Game")
        BOOK = "book", _("Book or guide")

    class Status(models.TextChoices):
        DRAFT = "draft", _("Draft")
        QUEUED = "queued", _("Waiting for review")
        IN_REVIEW = "in_review", _("In review")
        PUBLISHED = "published", _("Published")
        REJECTED = "rejected", _("Needs changes")
        HIDDEN = "hidden", _("Hidden")
        REMOVED = "removed", _("Removed")

    class Stage(models.TextChoices):
        IDEA = "idea", _("Idea")
        IN_DEVELOPMENT = "in_development", _("In development")
        EXPERIMENTAL = "experimental", _("Experimental")
        LAUNCHED = "launched", _("Launched")
        MAINTAINED = "maintained", _("Kept up to date")
        ARCHIVED = "archived", _("No longer updated")

    class Mode(models.TextChoices):
        OFFICIAL = "official", _("Official page")
        COMMUNITY = "community", _("Community page")
        EDITORIAL = "editorial", _("Editorial page")

    class ClaimStatus(models.TextChoices):
        UNCLAIMED = "unclaimed", "Unclaimed"
        PENDING = "pending", "Pending"
        CLAIMED = "claimed", "Claimed"
        DISPUTED = "disputed", "Disputed"

    class Price(models.TextChoices):
        UNKNOWN = "unknown", _("I don't know")
        FREE = "free", _("Free")
        FREEMIUM = "freemium", _("Free, with paid extras")
        PAID = "paid", _("Paid")
        SUBSCRIPTION = "subscription", _("Subscription")
        DONATION = "donation", _("Pay what you want")

    class Money(models.TextChoices):
        """Answer to "Want to earn money with it?" (D-081). Private: only the creator sees it."""

        NONE = "", "Not answered"
        SELLS = "sells", _("I already sell it or receive support")
        WANTS = "wants", _("Not yet, but I want to")
        SHOWCASE = "showcase", _("I just want to show it")

    class ProofMethod(models.TextChoices):
        NONE = "", "None"
        SITE_CODE = "site_code", _("Code on the site")
        REPO_FILE = "repo_file", _("File in the repository")
        GITHUB = "github", _("Connected with GitHub")
        PAGE_CODE = "page_code", _("Code in the page text")
        MANUAL = "manual", _("Explained to the team")

    class ProofStatus(models.TextChoices):
        NONE = "none", _("Not proven yet")
        AWAITING = "awaiting", _("A person will check it")
        VERIFIED = "verified", _("Proven")

    slug = models.SlugField(max_length=90, unique=True, null=True, blank=True)
    name = models.CharField(max_length=NAME_MAX, blank=True)
    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.PROJECT)
    format = models.CharField(max_length=10, choices=Format.choices, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    stage = models.CharField(max_length=16, choices=Stage.choices, default=Stage.LAUNCHED)
    submitted_at = models.DateTimeField(null=True, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)

    # Provenance (RF-PUB-02)
    publication_mode = models.CharField(max_length=10, choices=Mode.choices)
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    creator = models.ForeignKey(
        CreatorProfile, null=True, blank=True, on_delete=models.PROTECT, related_name="products"
    )
    managed_by = models.ForeignKey(
        CreatorProfile, null=True, blank=True, on_delete=models.SET_NULL, related_name="managed_products"
    )
    creator_credit = models.CharField(max_length=60, blank=True)  # who made it, typed on community drafts
    claim_status = models.CharField(
        max_length=10, choices=ClaimStatus.choices, default=ClaimStatus.UNCLAIMED
    )  # only the `claims` service changes it

    # Source and duplicates (RF-PUB-06)
    official_url = models.URLField(max_length=500)
    official_url_normalized = models.CharField(max_length=500)
    official_host = models.CharField(max_length=255, db_index=True)
    link_ok = models.BooleanField(null=True, blank=True)  # last check; None = never checked
    link_checked_at = models.DateTimeField(null=True, blank=True)
    source = models.ForeignKey(  # public project on GitHub (E-F4.3); also tells renamed ones apart
        SourceSnapshot, null=True, blank=True, on_delete=models.SET_NULL, related_name="products"
    )
    imported = models.JSONField(default=list, blank=True)  # draft fields GitHub filled, until saved

    # Attributes (RF-CAT-03/09, D-034)
    price_model = models.CharField(max_length=12, choices=Price.choices, default=Price.UNKNOWN)
    open_source = models.CharField(max_length=14, choices=Tri.choices, default=Tri.UNKNOWN)
    uses_ai = models.CharField(max_length=14, choices=Tri.choices, default=Tri.UNKNOWN)
    runs_in_browser = models.CharField(max_length=14, choices=Tri.choices, default=Tri.UNKNOWN)
    needs_install = models.CharField(max_length=14, choices=Tri.choices, default=Tri.UNKNOWN)
    needs_signup = models.CharField(max_length=14, choices=Tri.choices, default=Tri.UNKNOWN)
    works_offline = models.CharField(max_length=14, choices=Tri.choices, default=Tri.UNKNOWN)
    platforms = models.JSONField(default=list, blank=True)  # keys of PLATFORMS
    content_languages = models.JSONField(default=list, blank=True)  # keys of CONTENT_LANGUAGES
    format_attrs = models.JSONField(default=dict, blank=True)  # validated in services

    money_intent = models.CharField(max_length=10, choices=Money.choices, default=Money.NONE, blank=True)

    # Proof of link, required for Official (RF-PUB-01)
    need_other = models.CharField(max_length=NEED_OTHER_MAX, blank=True)  # "other" as the main need
    proof_code = models.CharField(max_length=40)
    proof_method = models.CharField(
        max_length=10, choices=ProofMethod.choices, default=ProofMethod.NONE, blank=True
    )
    proof_status = models.CharField(max_length=10, choices=ProofStatus.choices, default=ProofStatus.NONE)
    proof_note = models.TextField(max_length=NOTE_MAX, blank=True)
    proof_verified_at = models.DateTimeField(null=True, blank=True)

    review_case_id = models.BigIntegerField(null=True, blank=True)  # latest publication case
    featured_at = models.DateTimeField(null=True, blank=True)  # chosen by the team for Explore (D-088)
    picked_at = models.DateTimeField(null=True, blank=True)  # discovery of the week, by the team (D-088)

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(
                fields=["official_url_normalized"],
                condition=models.Q(status__in=LIVE_STATUSES),
                name="catalog_one_live_product_per_link",
            ),
            models.CheckConstraint(
                condition=models.Q(status="draft") | models.Q(creator__isnull=False, slug__isnull=False),
                name="catalog_submitted_has_creator_and_slug",
            ),
            models.CheckConstraint(
                condition=~models.Q(kind="reference") | models.Q(publication_mode="editorial"),
                name="catalog_reference_is_editorial",
            ),
            # Official only with a proven link: the database itself refuses anything else.
            models.CheckConstraint(
                condition=~models.Q(publication_mode="official", status="published")
                | models.Q(proof_status="verified"),
                name="catalog_official_needs_proof",
            ),
            models.CheckConstraint(
                condition=models.Q(
                    status__in=[
                        "draft",
                        "queued",
                        "in_review",
                        "published",
                        "rejected",
                        "hidden",
                        "removed",
                    ]
                ),
                name="catalog_status_valid",
            ),
        ]
        indexes: ClassVar[list[models.Index]] = [
            models.Index(fields=["status", "kind", "-published_at"], name="catalog_listing"),
            models.Index(fields=["creator", "status"], name="catalog_by_creator"),
        ]

    def __str__(self) -> str:
        return f"Product {self.pk}"


class Need(TimeStamped):
    """What a creation helps with, or the genre of a game (D-082). Texts by public language."""

    class Kind(models.TextChoices):
        NEED = "need", _("What it helps with")
        GENRE = "genre", _("Game genres")

    key = models.SlugField(max_length=50, unique=True)
    kind = models.CharField(max_length=5, choices=Kind.choices, default=Kind.NEED)
    names = models.JSONField(default=dict)
    hints = models.JSONField(default=dict, blank=True)
    synonyms = models.JSONField(default=dict, blank=True)  # language -> words people use (guided answer)
    position = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering: ClassVar[list[str]] = ["position", "pk"]

    def __str__(self) -> str:
        return self.key


class ProductNeed(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="need_links")
    need = models.ForeignKey(Need, on_delete=models.PROTECT, related_name="product_links")
    position = models.PositiveSmallIntegerField(default=0)  # 0 = main one

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(fields=["product", "need"], name="catalog_need_once"),
            models.UniqueConstraint(fields=["product", "position"], name="catalog_one_need_per_position"),
        ]

    def __str__(self) -> str:
        return f"{self.product_id}: {self.need_id}"


class ProductTranslation(TimeStamped):
    """Original text plus optional translations. Machine translation is never stored here."""

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="translations")
    language = models.CharField(max_length=10)
    is_original = models.BooleanField(default=False)
    tagline = models.CharField(max_length=TAGLINE_MAX, blank=True)
    description = models.TextField(max_length=DESCRIPTION_MAX, blank=True)

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(fields=["product", "language"], name="catalog_one_text_per_language"),
            models.UniqueConstraint(
                fields=["product"], condition=models.Q(is_original=True), name="catalog_one_original"
            ),
        ]

    def __str__(self) -> str:
        return f"Text {self.pk}"


class ProductMedia(TimeStamped):
    """Images sent by the creator. Community pages only use the generated cover."""

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="media")
    file = models.FileField(upload_to="covers/")
    position = models.PositiveSmallIntegerField(default=0)  # 0 = cover

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(fields=["product", "position"], name="catalog_one_media_per_position"),
        ]

    def __str__(self) -> str:
        return f"Media {self.pk}"


class DistributionLink(TimeStamped):
    class Role(models.TextChoices):
        PRIMARY = "primary", _("Main link")
        SALES = "sales", _("Where it is sold or supported")
        EXTRA = "extra", _("Other link")

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="links")
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.EXTRA)
    kind = models.CharField(max_length=20)  # creators.services.link_kind: github, amazon, website…
    url = models.URLField(max_length=500)

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(
                fields=["product", "role"],
                condition=models.Q(role__in=["primary", "sales"]),
                name="catalog_one_main_and_one_sales_link",
            ),
        ]

    def __str__(self) -> str:
        return f"Link {self.pk}"


class OwnershipHistory(models.Model):
    """Who had each creation before (insert only)."""

    class Reason(models.TextChoices):
        CLAIM = "claim", "Claim"
        MERGE = "merge", "Merge"
        TRANSFER = "transfer", "Transfer"
        DISPUTE = "dispute", "Dispute"
        ADMIN = "admin", "Administration"
        ACCOUNT_DELETED = "account_deleted", "Account deleted"
        TEAM_CLOSED = "team_closed", "Team closed"

    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="ownership_history")
    from_profile = models.ForeignKey(CreatorProfile, on_delete=models.PROTECT, related_name="+")
    to_profile = models.ForeignKey(CreatorProfile, on_delete=models.PROTECT, related_name="+")
    reason = models.CharField(max_length=16, choices=Reason.choices)
    claim_id = models.BigIntegerField(null=True, blank=True)
    actor_id = models.BigIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Ownership change {self.pk}"


PLATFORMS = {
    "web": pgettext_lazy("platform", "Browser"),
    "windows": "Windows",
    "macos": "macOS",
    "linux": "Linux",
    "android": "Android",
    "ios": "iPhone / iPad",
}
CONTENT_LANGUAGES = {
    "en": "English",
    "pt-BR": "Português",
    "es": "Español",
    "fr": "Français",
    "de": "Deutsch",
    "it": "Italiano",
}


SPOT_TITLE_MAX = 60
SPOT_TEXT_MAX = 140
SPOT_LABEL_MAX = 30
SLIDES_MAX = 5
HOUSES = 2


class Spot(TimeStamped):
    """Top of Explore (D-095): a slide of the rotating highlight or one of the two house spaces.

    A slide either points to a live creation (cover and name come from it) or carries its own image,
    title and link. Texts are per language ({"pt-br": "...", ...}); an empty one falls back to another.
    """

    class Place(models.TextChoices):
        SLIDE = "slide", _("Rotating highlight")
        HOUSE = "house", _("House space")

    place = models.CharField(max_length=5, choices=Place.choices)
    position = models.PositiveSmallIntegerField(default=0)
    product = models.ForeignKey(Product, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    labels = models.JSONField(default=dict, blank=True)  # small line above the title
    titles = models.JSONField(default=dict, blank=True)
    texts = models.JSONField(default=dict, blank=True)  # the team's sentence
    url = models.CharField(max_length=500, blank=True)  # a path of the site or an https address
    image = models.FileField(upload_to="spots/", blank=True)
    starts_on = models.DateField(null=True, blank=True)
    ends_on = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )

    class Meta:
        ordering: ClassVar = ["place", "position", "pk"]

    def __str__(self) -> str:
        return f"Spot {self.pk} ({self.place})"


class SpotVersion(models.Model):
    """What a spot looked like before a change; "Undo" puts the newest one back."""

    spot = models.ForeignKey(Spot, on_delete=models.CASCADE, related_name="versions")
    data = models.JSONField(default=dict)
    image = models.CharField(max_length=200, blank=True)
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering: ClassVar = ["-created_at", "-pk"]

    def __str__(self) -> str:
        return f"Spot version {self.pk}"
