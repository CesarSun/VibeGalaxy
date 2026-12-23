"""Collections (E-F4.8; docs/04a-esquema-logico.md §3.6, D-048, D-052, D-059)."""

from __future__ import annotations

from typing import ClassVar

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

TITLE_MAX = 80
DESCRIPTION_MAX = 600
NOTE_MAX = 200
COVERS = 4


class Collection(models.Model):
    """In the beta only the team makes collections (D-059); any account may follow them."""

    class Owner(models.TextChoices):
        TEAM = "team", _("Team")
        COMMUNITY = "community", _("Community")

    class Status(models.TextChoices):
        DRAFT = "draft", _("Draft")
        PUBLISHED = "published", _("Published")
        HIDDEN = "hidden", _("Hidden")
        REMOVED = "removed", _("Removed")

    slug = models.SlugField(max_length=90, unique=True)
    owner_kind = models.CharField(max_length=10, choices=Owner.choices, default=Owner.TEAM)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    profile_id = models.BigIntegerField(null=True, blank=True)  # creator profile shown (community)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    is_featured = models.BooleanField(default=False)
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.CheckConstraint(
                condition=models.Q(is_featured=False) | models.Q(owner_kind="team"),
                name="collections_featured_by_team",
            ),
        ]

    def __str__(self) -> str:
        return self.slug


class CollectionTranslation(models.Model):
    collection = models.ForeignKey(Collection, on_delete=models.CASCADE, related_name="translations")
    language = models.CharField(max_length=10)
    is_original = models.BooleanField(default=True)
    title = models.CharField(max_length=TITLE_MAX)
    description = models.TextField(max_length=DESCRIPTION_MAX, blank=True)

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(
                fields=["collection", "language"], name="collections_one_text_per_language"
            ),
        ]

    def __str__(self) -> str:
        return self.title


class CollectionItem(models.Model):
    collection = models.ForeignKey(Collection, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey("catalog.Product", on_delete=models.CASCADE, related_name="+")
    position = models.PositiveIntegerField(default=0)
    note = models.CharField(max_length=NOTE_MAX, blank=True)  # "why it is here"
    is_cover = models.BooleanField(default=False)
    added_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(fields=["collection", "product"], name="collections_item_once"),
        ]
        ordering: ClassVar[list[str]] = ["position", "pk"]

    def __str__(self) -> str:
        return f"{self.collection_id}#{self.position}"


class CollectionFollow(models.Model):
    """Private: only the total is public."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+")
    collection = models.ForeignKey(Collection, on_delete=models.CASCADE, related_name="follows")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(fields=["user", "collection"], name="collections_follow_once"),
        ]

    def __str__(self) -> str:
        return f"{self.user_id} → {self.collection_id}"
