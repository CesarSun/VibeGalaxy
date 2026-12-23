"""Own events, without IP (E-F4.5 part 2; docs/04-arquitetura.md §8, docs/04a-esquema-logico.md §3.9)."""

from __future__ import annotations

from typing import ClassVar

from django.db import models


class InteractionEvent(models.Model):
    """One kind of action, by one visitor, on one thing, once a day.

    `visitor` is a pseudonym: a hash of the connection with a random key of the day that is
    deleted when the day ends, so nobody can link it to a person or to another day.
    """

    class Type(models.TextChoices):
        VIEW = "product_view", "product view"
        CLICK = "outbound_click", "outbound click"
        SEARCH = "search", "search"

    day = models.DateField()
    type = models.CharField(max_length=20, choices=Type.choices)
    target_type = models.CharField(max_length=20)  # product | term
    target_id = models.BigIntegerField()
    visitor = models.CharField(max_length=32)
    props = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(
                fields=["visitor", "type", "target_type", "target_id", "day"], name="events_once_a_day"
            ),
        ]
        indexes: ClassVar[list[models.Index]] = [models.Index(fields=["day", "type"], name="events_day_type")]

    def __str__(self) -> str:
        return f"{self.day} {self.type} {self.target_type}:{self.target_id}"


class DaySecret(models.Model):
    """Random key of the day for the visitor pseudonym; deleted once the day is over."""

    day = models.DateField(unique=True)
    value = models.CharField(max_length=64)

    def __str__(self) -> str:
        return str(self.day)


class ProductDailyStats(models.Model):
    """Totals of a creation per day: the only source of the showcases and of the creator's numbers."""

    product_id = models.BigIntegerField()
    day = models.DateField()
    views = models.PositiveIntegerField(default=0)
    outbound_clicks = models.PositiveIntegerField(default=0)
    favorites = models.PositiveIntegerField(default=0)
    recommendations = models.PositiveIntegerField(default=0)

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(fields=["product_id", "day"], name="events_product_day"),
        ]

    def __str__(self) -> str:
        return f"{self.product_id} {self.day}"
