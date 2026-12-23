"""Showcases (E-F4.5 part 2; docs/04a-esquema-logico.md §3.10)."""

from __future__ import annotations

from typing import ClassVar

from django.db import models


class ShelfResult(models.Model):
    """The list a showcase showed on a day, with the version of the rule (light audit, RNF-11).

    Reading always goes through `catalog.services.public()`: what leaves the site disappears at once.
    """

    shelf = models.CharField(max_length=40)
    scope = models.CharField(max_length=40, default="all")
    day = models.DateField()
    target_type = models.CharField(max_length=20, default="product")
    ids = models.JSONField(default=list)
    rule_version = models.CharField(max_length=20)
    seed = models.CharField(max_length=20, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(fields=["shelf", "scope", "day"], name="discovery_shelf_day"),
        ]

    def __str__(self) -> str:
        return f"{self.shelf} {self.scope} {self.day}"
