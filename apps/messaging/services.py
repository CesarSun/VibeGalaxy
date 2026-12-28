"""Public API of the `messaging` app (D-092): "Talk to the maker".

Part 1: the message goes to the creator by e-mail. Nobody sees anyone's address; when the creator
answers from their own e-mail program, the answer goes straight to the person who wrote, and only
then do the two see each other's address. "This is spam" in the e-mail opens a case in the team
queue; the team may block the sender from writing again.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from typing import Any

from django.conf import settings
from django.core import signing
from django.db import transaction
from django.db.models import Q, QuerySet
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy

from apps.audit import services as audit
from apps.catalog import services as catalog
from apps.catalog.models import Product
from apps.creators import services as creators
from apps.creators.models import CreatorMembership, CreatorProfile
from apps.identity.models import User
from apps.messaging.models import (
    TEXT_MAX,
    TEXT_MIN,
    ContactMessage,
    Conversation,
    ConversationMessage,
    ConversationRead,
    MessagingBlock,
)
from apps.moderation import services as moderation
from apps.moderation.models import ModerationCase
from apps.notifications.services import EmailNotSendable, register_email, send_email

TARGET = "contact_message"
TALK = "conversation_message"  # a message inside a conversation, when reported
REPLIES_PER_HOUR = 30
PER_DAY = 5  # messages a person may send in 24 hours
KEEP_DAYS = 90
SPAM_SALT = "messaging.spam"
Topic = ContactMessage.Topic


class MessageRefused(Exception):
    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


ERRORS = {
    "closed": gettext_lazy("This creator is not receiving messages."),
    "own": gettext_lazy("This is your own profile."),
    "topic": gettext_lazy("Choose what the message is about."),
    "short": gettext_lazy("Write a little more (at least %(n)s letters)."),
    "long": gettext_lazy("The message is too long (at most %(n)s letters)."),
    "blocked_words": gettext_lazy("The message has words or sites that are not allowed on VibeGalaxy."),
    "blocked": _(
        "Your account can no longer send messages. Write to the team if you think this is a mistake."
    ),
    "again": gettext_lazy(
        "You already wrote to this creator today. Wait for the answer, or try again tomorrow."
    ),
    "limit": gettext_lazy("You reached today's limit of messages. Try again tomorrow."),
    "too_fast": gettext_lazy("Many messages in a short time. Wait a little and try again."),
    "gone": gettext_lazy("This conversation is not available."),
}


def error_text(error: MessageRefused) -> str:
    text = str(ERRORS.get(error.code, ERRORS["closed"]))
    return text % {"n": TEXT_MAX if error.code == "long" else TEXT_MIN} if "%(n)s" in text else text


def recipients(profile: CreatorProfile) -> list[User]:
    """Who reads the messages: the person, or the owner and administrators of a team."""
    if profile.kind == CreatorProfile.Kind.PERSONAL:
        user = profile.personal_user
        return [user] if user is not None and user.is_active and user.email else []
    roles = (CreatorMembership.Role.OWNER, CreatorMembership.Role.ADMIN)
    rows = CreatorMembership.objects.filter(profile=profile, role__in=roles).select_related("user")
    return [row.user for row in rows if row.user.is_active and row.user.email]


def accepts(profile: CreatorProfile | None) -> bool:
    """The button shows only when the creator left messages on and someone can read them."""
    if profile is None or profile.status != CreatorProfile.Status.ACTIVE:
        return False
    if not (profile.contact_by_email or profile.contact_on_site):
        return False
    return bool(profile.handle) and bool(recipients(profile))


def channels(profile: CreatorProfile) -> list[str]:
    """How this creator accepts contact: "site" (a conversation here) first, then "email"."""
    return [c for c, on in (("site", profile.contact_on_site), ("email", profile.contact_by_email)) if on]


def _is_member(user: User, profile: CreatorProfile) -> bool:
    if profile.personal_user_id == user.pk:
        return True
    return CreatorMembership.objects.filter(profile=profile, user=user).exists()


def why_not(user: User, profile: CreatorProfile) -> str:
    """The reason a person cannot write to this creator now, or ""."""
    if not accepts(profile):
        return "closed"
    if _is_member(user, profile):
        return "own"
    if MessagingBlock.objects.filter(user=user).exists():
        return "blocked"
    since = timezone.now() - timedelta(days=1)
    mails = ContactMessage.objects.filter(sender=user, created_at__gte=since)
    talks = Conversation.objects.filter(starter=user, created_at__gte=since)
    if mails.filter(profile=profile).exists() or talks.filter(profile=profile).exists():
        return "again"
    if mails.count() + talks.count() >= PER_DAY:
        return "limit"
    return ""


def _check_text(text: str) -> str:
    text = text.strip()
    if len(text) < TEXT_MIN:
        raise MessageRefused("short")
    if len(text) > TEXT_MAX:
        raise MessageRefused("long")
    if moderation.screen([text], []):
        raise MessageRefused("blocked_words")
    return text


@transaction.atomic
def send(
    user: User, profile: CreatorProfile, topic: str, text: str, product: Product | None = None
) -> ContactMessage:
    if topic not in Topic.values:
        raise MessageRefused("topic")
    reason = why_not(user, profile) or ("" if profile.contact_by_email else "closed")
    if reason:
        raise MessageRefused(reason)
    text = _check_text(text)
    if product is not None and product.creator_id != profile.pk:
        product = None
    message = ContactMessage.objects.create(
        sender=user, profile=profile, product=product, topic=topic, text=text
    )
    for person in recipients(profile):
        send_email(
            "messaging/contact",
            person.email,
            person.ui_language,
            {"message_id": message.pk, "to": person.pk},
            user_id=person.pk,
        )
    audit.record("message.sent", target_type=TARGET, target_id=message.pk, actor_id=user.pk)
    return message


# --- Conversations on VibeGalaxy (part 2) -------------------------------------------------------------


@transaction.atomic
def start(
    user: User, profile: CreatorProfile, topic: str, text: str, product: Product | None = None
) -> Conversation:
    """A new conversation with the creator. The other side gets an e-mail notice with a link."""
    if topic not in Topic.values:
        raise MessageRefused("topic")
    reason = why_not(user, profile) or ("" if profile.contact_on_site else "closed")
    if reason:
        raise MessageRefused(reason)
    text = _check_text(text)
    if product is not None and product.creator_id != profile.pk:
        product = None
    now = timezone.now()
    talk = Conversation.objects.create(
        profile=profile, starter=user, product=product, topic=topic, last_message_at=now
    )
    first = ConversationMessage.objects.create(conversation=talk, author=user, text=text)
    _mark_read(talk, user, first.created_at)
    _notify(talk, first, new=True)
    audit.record("conversation.started", target_type="conversation", target_id=talk.pk, actor_id=user.pk)
    return talk


def starter_name(talk: Conversation) -> str:
    """How the creator side sees the person who started: their profile name, or @address."""
    profile = creators.personal_profile(talk.starter)
    if profile is not None and profile.display_name:
        return profile.display_name
    return str(_("A VibeGalaxy user"))


def participants(talk: Conversation) -> list[User]:
    """The person who started it and whoever reads for the creator today."""
    people = [talk.starter, *recipients(talk.profile)]
    return list({person.pk: person for person in people if person.is_active}.values())


def may_read(user: User, talk: Conversation) -> bool:
    return talk.starter_id == user.pk or any(person.pk == user.pk for person in recipients(talk.profile))


def mine(user: User) -> QuerySet[Conversation]:
    """Conversations the person takes part in, newest activity first."""
    profiles = CreatorMembership.objects.filter(
        user=user, role__in=(CreatorMembership.Role.OWNER, CreatorMembership.Role.ADMIN)
    ).values_list("profile_id", flat=True)
    own = CreatorProfile.objects.filter(personal_user=user).values_list("pk", flat=True)
    return (
        Conversation.objects.filter(Q(starter=user) | Q(profile_id__in=profiles) | Q(profile_id__in=own))
        .select_related("profile", "starter", "product")
        .order_by("-last_message_at")
    )


def _mark_read(talk: Conversation, user: User, when: Any = None) -> None:
    ConversationRead.objects.update_or_create(
        conversation=talk, user=user, defaults={"read_at": when or timezone.now()}
    )


def open_for(user: User, talk: Conversation) -> list[ConversationMessage]:
    """The messages, oldest first; opening marks them as read."""
    if not may_read(user, talk):
        raise MessageRefused("gone")
    _mark_read(talk, user)
    return list(talk.messages.select_related("author").order_by("created_at", "pk"))


def unread(user: User, talks: list[Conversation]) -> set[int]:
    """Which of these conversations have something new for the person."""
    seen = dict(
        ConversationRead.objects.filter(user=user, conversation__in=talks).values_list(
            "conversation_id", "read_at"
        )
    )
    return {talk.pk for talk in talks if talk.pk not in seen or seen[talk.pk] < talk.last_message_at}


def unread_count(user: User) -> int:
    talks = list(mine(user)[:200])
    newer = ConversationMessage.objects.filter(conversation__in=talks).exclude(author=user)
    with_news = set(newer.values_list("conversation_id", flat=True))
    return len(unread(user, [talk for talk in talks if talk.pk in with_news]))


@transaction.atomic
def reply(user: User, talk: Conversation, text: str) -> ConversationMessage:
    if not may_read(user, talk):
        raise MessageRefused("gone")
    if MessagingBlock.objects.filter(user=user).exists():
        raise MessageRefused("blocked")
    hour = timezone.now() - timedelta(hours=1)
    if ConversationMessage.objects.filter(author=user, created_at__gte=hour).count() >= REPLIES_PER_HOUR:
        raise MessageRefused("too_fast")
    text = _check_text(text)
    message = ConversationMessage.objects.create(conversation=talk, author=user, text=text)
    talk.last_message_at = message.created_at
    talk.save(update_fields=["last_message_at"])
    _mark_read(talk, user, message.created_at)
    _notify(talk, message, new=False)
    return message


def _notify(talk: Conversation, message: ConversationMessage, *, new: bool) -> None:
    """One e-mail per batch: only people who had read everything before this message get one."""
    reads = dict(ConversationRead.objects.filter(conversation=talk).values_list("user_id", "read_at"))
    before = (
        ConversationMessage.objects.filter(conversation=talk, created_at__lt=message.created_at)
        .exclude(pk=message.pk)
        .order_by("-created_at")
        .first()
    )
    for person in participants(talk):
        if person.pk == message.author_id or not person.email:
            continue
        last_read = reads.get(person.pk)
        if (
            before is not None
            and before.author_id != person.pk
            and (last_read is None or last_read < before.created_at)
        ):
            continue  # an earlier notice is still unread
        send_email(
            "messaging/conversation",
            person.email,
            person.ui_language,
            {"message_id": message.pk, "new": new, "to": person.pk},
            user_id=person.pk,
        )


@transaction.atomic
def report_talk(message: ConversationMessage, user: User) -> None:
    """Someone in the conversation reports a message from the other side: only it goes to the team."""
    if message.author_id == user.pk or not may_read(user, message.conversation):
        raise MessageRefused("gone")
    if message.reported_at is None:
        message.reported_at = timezone.now()
        message.save(update_fields=["reported_at"])
    moderation.open_case(TALK, message.pk, ModerationCase.Kind.MESSAGE, priority=ModerationCase.Priority.SPAM)
    audit.record("message.reported", target_type=TALK, target_id=message.pk, actor_id=user.pk)


# --- "This is spam" ------------------------------------------------------------------------------


def spam_token(message: ContactMessage, reader_id: int) -> str:
    return signing.dumps({"m": message.pk, "r": reader_id}, salt=SPAM_SALT)


def from_token(token: str) -> tuple[ContactMessage, int] | None:
    try:
        data = signing.loads(token, salt=SPAM_SALT, max_age=timedelta(days=KEEP_DAYS))
    except signing.BadSignature:
        return None
    message = ContactMessage.objects.select_related("sender", "profile").filter(pk=data.get("m")).first()
    return (message, int(data.get("r") or 0)) if message is not None else None


@transaction.atomic
def report_spam(message: ContactMessage, reader_id: int) -> None:
    """The creator says the message is spam: the team decides. Repeating does nothing new."""
    if message.reported_at is None:
        message.reported_at = timezone.now()
        message.save(update_fields=["reported_at"])
    moderation.open_case(
        TARGET, message.pk, ModerationCase.Kind.MESSAGE, priority=ModerationCase.Priority.SPAM
    )
    audit.record("message.reported", target_type=TARGET, target_id=message.pk, actor_id=reader_id or None)


def _author_of(case: ModerationCase) -> int | None:
    if case.target_type == TALK:
        return (
            ConversationMessage.objects.filter(pk=case.target_id).values_list("author_id", flat=True).first()
        )
    return ContactMessage.objects.filter(pk=case.target_id).values_list("sender_id", flat=True).first()


def _apply(case: ModerationCase) -> None:
    """Refusing the message blocks its author from writing again; approving just closes."""
    author = _author_of(case)
    if author is None or case.decision == ModerationCase.Decision.APPROVE:
        return
    MessagingBlock.objects.get_or_create(user_id=author)


def _present(case: ModerationCase) -> moderation.Presentation | None:
    if case.target_type == TALK:
        talk_message = (
            ConversationMessage.objects.select_related("author", "conversation__profile")
            .filter(pk=case.target_id)
            .first()
        )
        if talk_message is None:
            return None
        author, profile = talk_message.author, talk_message.conversation.profile
        topic, text = talk_message.conversation.get_topic_display(), talk_message.text
    else:
        message = ContactMessage.objects.select_related("sender", "profile").filter(pk=case.target_id).first()
        if message is None:
            return None
        author, profile, topic, text = (
            message.sender,
            message.profile,
            message.get_topic_display(),
            message.text,
        )
    sender = creators.personal_profile(author)
    who = f"@{sender.handle}" if sender is not None and sender.handle else _("A VibeGalaxy user")
    week = timezone.now() - timedelta(days=7)
    reports = (
        ContactMessage.objects.filter(sender=author, reported_at__gte=week).count()
        + ConversationMessage.objects.filter(author=author, reported_at__gte=week).count()
    )
    url = reverse("creators:profile", args=[profile.handle]) if profile.handle else ""
    return moderation.Presentation(
        title=_("Message reported as spam: %(who)s → @%(to)s") % {"who": who, "to": profile.handle},
        subtitle=_("Refusing blocks this account from sending messages. Nobody is told."),
        sender=str(who),
        url=url,
        facts=[
            moderation.Fact(_("About"), str(topic)),
            moderation.Fact(_("Spam reports against this account in 7 days"), str(reports)),
        ],
        texts=[moderation.Fact(_("Message"), text)],
        approve_label=str(_("It is not spam")),
        reject_label=str(_("Block messages from this account")),
    )


# --- E-mail, account lifecycle, cleaning -----------------------------------------------------------


def _email(context: dict[str, Any]) -> dict[str, Any]:
    message = (
        ContactMessage.objects.select_related("sender", "profile", "product")
        .filter(pk=int(context.get("message_id") or 0))
        .first()
    )
    if message is None or not message.sender.is_active or not message.sender.email:
        raise EmailNotSendable("message no longer exists")
    sender = creators.personal_profile(message.sender)
    handle = sender.handle if sender is not None and sender.handle else ""
    name = (sender.display_name if sender is not None else "") or (f"@{handle}" if handle else "")
    site = settings.SITE_URL
    profile = message.profile
    edit = (
        reverse("creators:edit")
        if profile.kind == CreatorProfile.Kind.PERSONAL
        else reverse("creators:team_edit", args=[profile.pk])
    )
    product = message.product
    token = spam_token(message, int(context.get("to") or 0))
    return {
        "reply_to": message.sender.email,
        "topic": message.get_topic_display(),
        "name": name or _("A VibeGalaxy user"),
        "sender_url": f"{site}{reverse('creators:profile', args=[handle])}" if handle else "",
        "profile_name": profile.display_name,
        "team": profile.kind == CreatorProfile.Kind.TEAM,
        "product_name": product.name if product is not None else "",
        "text": message.text,
        "spam_url": f"{site}{reverse('messaging:spam', args=[token])}",
        "stop_url": f"{site}{edit}#contact",
    }


def _stop_url(profile: CreatorProfile) -> str:
    if profile.kind == CreatorProfile.Kind.PERSONAL:
        edit = reverse("creators:edit")
    else:
        edit = reverse("creators:team_edit", args=[profile.pk])
    return f"{settings.SITE_URL}{edit}#contact"


def _conversation_email(context: dict[str, Any]) -> dict[str, Any]:
    message = (
        ConversationMessage.objects.select_related("author", "conversation__profile", "conversation__product")
        .filter(pk=int(context.get("message_id") or 0))
        .first()
    )
    if message is None:
        raise EmailNotSendable("message no longer exists")
    talk = message.conversation
    author = creators.personal_profile(message.author)
    name = (author.display_name if author is not None else "") or _("A VibeGalaxy user")
    if message.author_id != talk.starter_id:  # the creator side answers as the creator
        name = talk.profile.display_name
    return {
        "name": name,
        "new": bool(context.get("new")),
        "topic": talk.get_topic_display(),
        "product_name": talk.product.name if talk.product is not None else "",
        "url": f"{settings.SITE_URL}{reverse('messaging:conversation', args=[talk.pk])}",
        "stop_url": _stop_url(talk.profile) if int(context.get("to") or 0) != talk.starter_id else "",
    }


def forget(user_id: int) -> None:
    """A deleted account takes its sent messages with it (a case in the queue loses its target)."""
    ContactMessage.objects.filter(sender_id=user_id).delete()
    Conversation.objects.filter(starter_id=user_id).delete()
    ConversationMessage.objects.filter(author_id=user_id).delete()
    MessagingBlock.objects.filter(user_id=user_id).delete()


def export(user: User) -> dict[str, Any]:
    rows = ContactMessage.objects.filter(sender=user).select_related("profile").order_by("created_at")
    return {
        "messages_sent": [
            {"to": f"@{m.profile.handle}", "about": m.topic, "text": m.text, "date": m.created_at.isoformat()}
            for m in rows
        ],
        "conversation_messages": [
            {
                "conversation": m.conversation_id,
                "with": f"@{m.conversation.profile.handle}",
                "text": m.text,
                "date": m.created_at.isoformat(),
            }
            for m in ConversationMessage.objects.filter(author=user)
            .select_related("conversation__profile")
            .order_by("created_at")
        ],
    }


def clean_up(days: int = KEEP_DAYS) -> int:
    """Messages are kept 90 days, unless the team is still looking at one."""
    cutoff = timezone.now() - timedelta(days=days)
    waiting = moderation.queue().filter(target_type=TARGET).values_list("target_id", flat=True)
    deleted, _rows = (
        ContactMessage.objects.filter(created_at__lt=cutoff).exclude(pk__in=list(waiting)).delete()
    )
    return deleted


@dataclass(frozen=True)
class Contact:
    """What a page needs to show "Talk to the maker"."""

    url: str
    name: str
    channels: list[str]
    topics: list[tuple[str, Any]]


def contact_for(profile: CreatorProfile | None, product: Product | None = None) -> Contact | None:
    if profile is None or not accepts(profile):
        return None
    url = reverse("messaging:contact", args=[profile.handle])
    if product is not None and product.slug:
        url += f"?from={product.slug}"
    return Contact(url=url, name=profile.display_name, channels=channels(profile), topics=Topic.choices)


def _page(product: Product) -> dict[str, Any]:
    official = product.publication_mode == Product.Mode.OFFICIAL
    return {"contact": contact_for(product.creator if official else None, product)}


def _profile(profile: CreatorProfile) -> dict[str, Any]:
    return {"contact": contact_for(profile)}


def install() -> None:
    register_email("messaging/contact", _email)
    catalog.register_page_extra(_page)
    creators.register_profile_extra(_profile)
    register_email("messaging/conversation", _conversation_email)
    for target in (TARGET, TALK):
        moderation.register_handler(target, _apply)
        moderation.register_presenter(target, _present)
