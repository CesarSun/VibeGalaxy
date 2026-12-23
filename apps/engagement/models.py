"""Saved creations and recommendations (E-F4.8; docs/04a-esquema-logico.md §3.7, D-045, D-058)."""

from __future__ import annotations

from typing import ClassVar

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

TEXT_MAX = 280
TEXT_MIN = 10


class Favorite(models.Model):
    """Private: only the person sees what they saved; others only see totals."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+")
    product = models.ForeignKey("catalog.Product", on_delete=models.CASCADE, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(fields=["user", "product"], name="engagement_favorite_once"),
        ]

    def __str__(self) -> str:
        return f"{self.user_id} ♥ {self.product_id}"


class Recommendation(models.Model):
    """ "I recommend" with a short reason; one per account and creation."""

    class Status(models.TextChoices):
        PENDING = "pending", _("Waiting for the team")
        PUBLISHED = "published", _("Published")
        HIDDEN = "hidden", _("Hidden")
        REMOVED = "removed", _("Removed")

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+")
    product = models.ForeignKey("catalog.Product", on_delete=models.CASCADE, related_name="+")
    text = models.CharField(max_length=TEXT_MAX)
    language = models.CharField(max_length=10, default="en")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(fields=["user", "product"], name="engagement_recommend_once"),
        ]
        indexes: ClassVar[list[models.Index]] = [
            models.Index(fields=["status", "published_at"], name="engagement_rec_live"),
        ]

    def __str__(self) -> str:
        return f"{self.user_id} → {self.product_id} ({self.status})"
