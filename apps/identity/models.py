"""Custom user model, required from the first migration (docs/04a-esquema-logico.md §3.1).

Name, avatar and country live on the public profile (creators), never here. Roles are the
groups in `ROLE_GROUPS`; OAuth and MFA data live in allauth's tables.
"""

from __future__ import annotations

import secrets
from datetime import timedelta
from typing import Any, ClassVar

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.db.models.functions import Lower
from django.utils import timezone


class UserManager(BaseUserManager["User"]):
    use_in_migrations = True

    def _create(self, email: str, password: str | None, **extra: Any) -> User:
        if not email:
            raise ValueError("email is required")
        user = self.model(email=self.normalize_email(email).lower(), **extra)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_user(self, email: str, password: str | None = None, **extra: Any) -> User:
        extra.setdefault("is_staff", False)
        extra.setdefault("is_superuser", False)
        return self._create(email, password, **extra)

    def create_superuser(self, email: str, password: str | None = None, **extra: Any) -> User:
        extra["is_staff"] = True
        extra["is_superuser"] = True
        return self._create(email, password, **extra)


# Privileged roles (RF-ID-05). Members must use MFA to reach privileged areas.
ROLE_GROUPS = ("curator", "moderator", "admin")


class Level(models.TextChoices):
    """Account levels (RF-ID-04, docs/03-descoberta.md §1). Recalculated by a job later."""

    NEW = "new", "New"
    STANDARD = "standard", "Standard"
    TRUSTED = "trusted", "Trusted"
    SUSPECT = "suspect", "Suspect"


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(max_length=254, unique=True)
    ui_language = models.CharField(max_length=10, default="en")
    level = models.CharField(max_length=10, choices=Level.choices, default=Level.NEW)
    level_changed_at = models.DateTimeField(null=True, blank=True)
    onboarded_at = models.DateTimeField(null=True, blank=True)
    anonymized_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)

    objects: ClassVar[UserManager] = UserManager()

    USERNAME_FIELD = "email"
    EMAIL_FIELD = "email"
    REQUIRED_FIELDS: ClassVar[list[str]] = []

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(Lower("email"), name="identity_user_email_ci_unique"),
        ]

    def __str__(self) -> str:
        return f"User {self.pk}"


INVITE_VALIDITY = timedelta(days=14)


def _new_invite_code() -> str:
    return secrets.token_urlsafe(24)


def _invite_expiry() -> Any:
    return timezone.now() + INVITE_VALIDITY


class BetaInvite(models.Model):
    """Closed beta: anyone can browse, signing up needs an invite for this e-mail (D-066)."""

    email = models.EmailField(max_length=254)
    language = models.CharField(max_length=10, default="en")  # language of the signup link
    code = models.CharField(max_length=64, unique=True, default=_new_invite_code, editable=False)
    invited_by = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL, related_name="+", editable=False
    )
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(default=_invite_expiry)
    used_by = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL, related_name="+", editable=False
    )
    used_at = models.DateTimeField(null=True, blank=True, editable=False)

    def __str__(self) -> str:
        return f"Invite {self.pk}"

    def save(self, *args: Any, **kwargs: Any) -> None:
        self.email = self.email.strip().lower()
        super().save(*args, **kwargs)

    @property
    def is_usable(self) -> bool:
        return self.used_at is None and self.expires_at > timezone.now()
