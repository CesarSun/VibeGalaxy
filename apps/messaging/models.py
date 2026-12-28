"""Contact with creators (D-092). Part 1: a message relayed by e-mail, without showing addresses."""

from __future__ import annotations

from typing import ClassVar

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

TEXT_MAX = 1000
TEXT_MIN = 10


class ContactMessage(models.Model):
    """One message to a creator. Kept 90 days (spam reports need it), then deleted."""

    class Topic(models.TextChoices):
        QUESTION = "question", _("Question")
        IDEA = "idea", _("Idea or suggestion")
        PARTNERSHIP = "partnership", _("Partnership")
        PROBLEM = "problem", _("I found a problem")

    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+")
    profile = models.ForeignKey("creators.CreatorProfile", on_delete=models.CASCADE, related_name="+")
    product = models.ForeignKey(
        "catalog.Product", on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    topic = models.CharField(max_length=12, choices=Topic.choices)
    text = models.CharField(max_length=TEXT_MAX)
    created_at = models.DateTimeField(auto_now_add=True)
    reported_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes: ClassVar[list[models.Index]] = [
            models.Index(fields=["sender", "created_at"], name="messaging_sent_recent"),
        ]

    def __str__(self) -> str:
        return f"{self.sender_id} → {self.profile_id} ({self.topic})"


class MessagingBlock(models.Model):
    """The team decided this account may no longer send messages (after spam reports)."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"blocked {self.user_id}"


class Conversation(models.Model):
    """Part 2 (D-092): a conversation on VibeGalaxy. Only the two sides read it; the team sees a
    message only when someone reports it. Kept while the accounts exist."""

    profile = models.ForeignKey("creators.CreatorProfile", on_delete=models.CASCADE, related_name="+")
    starter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+")
    product = models.ForeignKey(
        "catalog.Product", on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    topic = models.CharField(max_length=12, choices=ContactMessage.Topic.choices)
    created_at = models.DateTimeField(auto_now_add=True)
    last_message_at = models.DateTimeField()

    class Meta:
        indexes: ClassVar[list[models.Index]] = [
            models.Index(fields=["starter", "-last_message_at"], name="messaging_conv_starter"),
            models.Index(fields=["profile", "-last_message_at"], name="messaging_conv_profile"),
        ]

    def __str__(self) -> str:
        return f"{self.starter_id} ↔ {self.profile_id}"


class ConversationMessage(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="messages")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+")
    text = models.CharField(max_length=TEXT_MAX)
    created_at = models.DateTimeField(auto_now_add=True)
    reported_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes: ClassVar[list[models.Index]] = [
            models.Index(fields=["author", "created_at"], name="messaging_msg_author"),
        ]

    def __str__(self) -> str:
        return f"{self.author_id} in {self.conversation_id}"


class ConversationRead(models.Model):
    """Up to when each person read a conversation (unread counts and e-mail notices)."""

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="reads")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+")
    read_at = models.DateTimeField()

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(fields=["conversation", "user"], name="messaging_read_once"),
        ]

    def __str__(self) -> str:
        return f"{self.user_id} read {self.conversation_id}"
