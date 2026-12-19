from __future__ import annotations

from typing import Any

from django.conf import settings
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.contrib.auth.forms import AdminUserCreationForm, UserChangeForm
from django.forms import ModelForm
from django.http import HttpRequest
from django.urls import reverse
from django.utils import translation
from django.utils.html import format_html
from django.utils.safestring import SafeString

from apps.audit import services as audit
from apps.identity.models import BetaInvite, User


class UserCreationForm(AdminUserCreationForm):  # type: ignore[type-arg]
    class Meta:
        model = User
        fields = ("email",)


class UserEditForm(UserChangeForm):  # type: ignore[type-arg]
    class Meta:
        model = User
        fields = "__all__"


@admin.register(User)
class UserAdmin(DjangoUserAdmin):  # type: ignore[type-arg]
    form = UserEditForm
    add_form = UserCreationForm
    ordering = ("-date_joined",)
    list_display = ("id", "email", "level", "is_active", "is_staff", "date_joined")
    list_filter = ("level", "is_active", "is_staff", "is_superuser", "groups")
    search_fields = ("email",)
    readonly_fields = ("last_login", "date_joined", "level_changed_at", "onboarded_at", "anonymized_at")
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (
            "Account",
            {"fields": ("ui_language", "level", "level_changed_at", "onboarded_at", "anonymized_at")},
        ),
        ("Access", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Dates", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = ((None, {"classes": ("wide",), "fields": ("email", "password1", "password2")}),)


@admin.register(BetaInvite)
class BetaInviteAdmin(admin.ModelAdmin):  # type: ignore[type-arg]
    list_display = ("id", "email", "created_at", "expires_at", "used_at")
    search_fields = ("email",)
    fields = ("email", "expires_at", "signup_link", "invited_by", "used_by", "used_at")
    readonly_fields = ("signup_link", "invited_by", "used_by", "used_at")

    @admin.display(description="Signup link (send it to the person)")
    def signup_link(self, obj: BetaInvite) -> SafeString | str:
        if not obj.pk:
            return "Saved invites show their link here."
        with translation.override(settings.LANGUAGE_CODE):
            path = reverse("account_signup")
        return format_html("<code>{}?invite={}</code>", path, obj.code)

    def save_model(self, request: HttpRequest, obj: BetaInvite, form: ModelForm[Any], change: bool) -> None:
        if not change:
            obj.invited_by = request.user if isinstance(request.user, User) else None
        super().save_model(request, obj, form, change)
        if not change:
            audit.record("invite.created", target_type="beta_invite", target_id=obj.pk)
