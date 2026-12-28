"""Public profiles (docs/04a-esquema-logico.md §3.2, E-F4.1, D-057, D-079).

Every account gets one `personal` profile, created by a signal when the account is created
(`identity` never imports this app). Teams are created by people (teams.py, D-083); unclaimed
profiles stand for creators without an account.
"""

from __future__ import annotations

from typing import ClassVar

from django.conf import settings
from django.db import models
from django.db.models.functions import Lower
from django.utils.translation import gettext_lazy as _

from apps.core.models import TimeStamped

HANDLE_MAX = 30
DISPLAY_NAME_MAX = 60
BIO_MAX = 160
LOCATION_MAX = 60
MAX_LINKS = 6


class CreatorProfile(TimeStamped):
    class Kind(models.TextChoices):
        PERSONAL = "personal", _("Personal")
        TEAM = "team", _("Team")
        UNCLAIMED = "unclaimed", _("Not claimed yet")

    class Classification(models.TextChoices):
        SOLO = "solo", _("Solo creator")
        INDIE_TEAM = "indie_team", _("Indie team")
        STARTUP = "startup", _("Startup")
        OSS_COMMUNITY = "oss_community", _("Open source community")
        ESTABLISHED = "established", _("Established company")
        PENDING = "pending", _("Not classified yet")

    class ClassificationSource(models.TextChoices):
        SELF = "self", _("Declared by the creator")
        MODERATION = "moderation", _("Corrected by moderation")

    class Status(models.TextChoices):
        ACTIVE = "active", _("Active")
        SUSPENDED = "suspended", _("Suspended")
        ANONYMIZED = "anonymized", _("Anonymized")

    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.PERSONAL)
    personal_user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="personal_profile",
    )
    # Chosen by the person (never derived from the e-mail). Empty until chosen: the profile has
    # no public address and stays out of lists until it has a handle and a name (D-079).
    handle = models.CharField(max_length=HANDLE_MAX, null=True, blank=True)  # noqa: DJ001 - unique only when set
    display_name = models.CharField(max_length=DISPLAY_NAME_MAX, blank=True)
    bio = models.CharField(max_length=BIO_MAX, blank=True)
    bio_language = models.CharField(max_length=10, blank=True)
    avatar = models.FileField(upload_to="avatars/", blank=True)
    featured_work_id = models.BigIntegerField(null=True, blank=True)  # chosen creation on top (RF-ID-07)
    featured_at = models.DateTimeField(null=True, blank=True)  # creator of the Creators tab (D-090)
    featured_note = models.CharField(max_length=160, blank=True)  # the team's sentence about them
    contact_by_email = models.BooleanField(default=True)  # "Talk to the maker" by e-mail (D-092)
    contact_on_site = models.BooleanField(default=True)  # conversations on VibeGalaxy (D-092)
    location = models.CharField(max_length=LOCATION_MAX, blank=True)  # city or country, free text
    links = models.JSONField(default=list, blank=True)  # [{kind, url}], validated in services
    classification = models.CharField(
        max_length=14, choices=Classification.choices, default=Classification.PENDING
    )
    classification_source = models.CharField(
        max_length=10, choices=ClassificationSource.choices, default=ClassificationSource.SELF
    )
    classification_case_id = models.BigIntegerField(null=True, blank=True)  # moderation correction
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE)
    external_ref = models.CharField(max_length=120, null=True, blank=True)  # noqa: DJ001 - unique when set; e.g. github:<owner_id>

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(
                Lower("handle"), condition=models.Q(handle__isnull=False), name="creators_handle_ci_unique"
            ),
            models.UniqueConstraint(
                fields=["external_ref"],
                condition=models.Q(external_ref__isnull=False),
                name="creators_external_ref_unique",
            ),
            # A personal profile always points at its account, except once anonymized (§6).
            models.CheckConstraint(
                condition=models.Q(status="anonymized")
                | models.Q(kind="personal", personal_user__isnull=False)
                | (~models.Q(kind="personal") & models.Q(personal_user__isnull=True)),
                name="creators_personal_has_user",
            ),
            models.CheckConstraint(
                condition=models.Q(kind__in=["personal", "team", "unclaimed"]), name="creators_kind_valid"
            ),
            models.CheckConstraint(
                condition=models.Q(
                    classification__in=[
                        "solo",
                        "indie_team",
                        "startup",
                        "oss_community",
                        "established",
                        "pending",
                    ]
                ),
                name="creators_classification_valid",
            ),
        ]
        indexes: ClassVar[list[models.Index]] = [
            models.Index(fields=["status", "classification"], name="creators_listing"),
        ]

    def __str__(self) -> str:
        return f"Profile {self.pk}"


class CreatorMembership(TimeStamped):
    class Role(models.TextChoices):
        OWNER = "owner", _("Owner")
        ADMIN = "admin", _("Administrator")
        MEMBER = "member", _("Member")

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="memberships")
    profile = models.ForeignKey(CreatorProfile, on_delete=models.CASCADE, related_name="memberships")
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.MEMBER)

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(fields=["user", "profile"], name="creators_one_membership"),
        ]

    def __str__(self) -> str:
        return f"Membership {self.pk}"


class TeamInvite(TimeStamped):
    """Kept apart from memberships: an invitation gives no right at all until it is accepted."""

    class Status(models.TextChoices):
        PENDING = "pending", _("Pending")
        DECLINED = "declined", _("Declined")

    profile = models.ForeignKey(CreatorProfile, on_delete=models.CASCADE, related_name="invites")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="team_invites")
    role = models.CharField(max_length=10, choices=CreatorMembership.Role.choices)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    answered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(fields=["profile", "user"], name="creators_one_invite"),
            models.CheckConstraint(condition=~models.Q(role="owner"), name="creators_invite_never_owner"),
        ]

    def __str__(self) -> str:
        return f"Invite {self.pk}"


class DomainVerification(TimeStamped):
    """An address this profile proved: by a creation's proof or by "Verify" next to its links."""

    class Method(models.TextChoices):
        META_TAG = "meta_tag", _("Meta tag")
        DNS_TXT = "dns_txt", _("DNS TXT record")
        FILE = "file", _("File")
        GITHUB = "github", _("Connected with GitHub")

    class Status(models.TextChoices):
        PENDING = "pending", _("Pending")
        VERIFIED = "verified", _("Verified")
        FAILED = "failed", _("Failed")

    profile = models.ForeignKey(CreatorProfile, on_delete=models.CASCADE, related_name="domains")
    target = models.CharField(max_length=255)  # host, or host + path on path-based hosting
    method = models.CharField(max_length=10, choices=Method.choices)
    token = models.CharField(max_length=64)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    verified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(fields=["profile", "target"], name="creators_one_domain_per_profile"),
        ]

    def __str__(self) -> str:
        return f"Domain {self.pk}"


class HandleRedirect(TimeStamped):
    """An old address keeps leading to the profile after a change (301)."""

    old_handle = models.CharField(max_length=HANDLE_MAX)
    profile = models.ForeignKey(CreatorProfile, on_delete=models.CASCADE, related_name="old_handles")

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(Lower("old_handle"), name="creators_old_handle_ci_unique"),
        ]

    def __str__(self) -> str:
        return f"Redirect {self.pk}"
