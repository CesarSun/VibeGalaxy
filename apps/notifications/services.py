"""Public API of the `notifications` app.

Other apps must call only functions defined here (docs/04a-esquema-logico.md §1).

Product e-mails (E-F3.5): `send_email` stores an `EmailOutbox` row and queues its delivery.
The owning app registers a context builder for its template with `register_email`, so the
outbox keeps only IDs and the text is rendered at send time in the recipient's language.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import timedelta
from typing import Any

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template import TemplateDoesNotExist
from django.template.loader import render_to_string
from django.utils import timezone, translation

from apps.core.jobs import enqueue
from apps.notifications.models import EmailOutbox

ContextBuilder = Callable[[dict[str, Any]], dict[str, Any]]
_BUILDERS: dict[str, ContextBuilder] = {}
LANGUAGES = {code for code, _ in settings.LANGUAGES}


class EmailNotSendable(Exception):
    """The builder says the message no longer makes sense (e.g. the invite was cancelled)."""


def register_email(template: str, builder: ContextBuilder | None = None) -> None:
    """Declare a product e-mail. Templates: notifications/email/<template>_subject.txt,
    _message.txt and optional _message.html (paths relative to any templates dir)."""
    _BUILDERS[template] = builder or (lambda ctx: ctx)


def send_email(
    template: str,
    to_address: str,
    language: str,
    context: dict[str, Any] | None = None,
    user_id: int | None = None,
) -> EmailOutbox:
    if template not in _BUILDERS:
        raise KeyError(f"unregistered e-mail template {template!r}")
    language = language if language in LANGUAGES else settings.LANGUAGE_CODE
    row = EmailOutbox.objects.create(
        template=template, to_address=to_address, language=language, context=context or {}, user_id=user_id
    )
    if to_address.lower().endswith(".invalid"):  # reserved (RFC 2606): team and example accounts
        row.status = EmailOutbox.Status.FAILED
        row.save(update_fields=["status", "updated_at"])
        return row
    from apps.notifications.tasks import deliver

    enqueue(deliver, outbox_id=row.pk)
    return row


def render(row: EmailOutbox) -> EmailMultiAlternatives:
    base = f"notifications/email/{row.template}"
    with translation.override(row.language):  # the builder too: reasons and links follow the person
        context = {**_BUILDERS[row.template](dict(row.context)), "site_name": "VibeGalaxy"}
        subject = " ".join(render_to_string(f"{base}_subject.txt", context).split())
        body = render_to_string(f"{base}_message.txt", context)
        try:
            html: str | None = render_to_string(f"{base}_message.html", context)
        except TemplateDoesNotExist:
            html = None
    reply_to = context.get("reply_to")  # a builder may let the answer go straight to someone
    message = EmailMultiAlternatives(
        subject=settings.ACCOUNT_EMAIL_SUBJECT_PREFIX + subject,
        body=body,
        to=[row.to_address],
        reply_to=[reply_to] if reply_to else None,
    )
    if html:
        message.attach_alternative(html, "text/html")
    return message


def deliver_now(outbox_id: int) -> str:
    """Send one queued row. Returns the final status. Raises on transport errors so the
    queue retries; a row already sent is never sent twice."""
    row = EmailOutbox.objects.select_for_update().filter(pk=outbox_id).first()
    if row is None or row.status != EmailOutbox.Status.QUEUED:
        return row.status if row else "missing"
    row.attempts += 1
    try:
        message = render(row)
    except EmailNotSendable:
        row.status = EmailOutbox.Status.FAILED
        row.save(update_fields=["status", "attempts", "updated_at"])
        return row.status
    try:
        message.send()
    except Exception:
        row.save(update_fields=["attempts", "updated_at"])
        raise
    row.status = EmailOutbox.Status.SENT
    row.sent_at = timezone.now()
    row.save(update_fields=["status", "attempts", "sent_at", "updated_at"])
    return row.status


def purge_sent(days: int = 90) -> int:
    """Sent rows are deleted after 90 days (docs/04a-esquema-logico.md §3.11)."""
    cutoff = timezone.now() - timedelta(days=days)
    deleted, _ = EmailOutbox.objects.filter(status=EmailOutbox.Status.SENT, sent_at__lt=cutoff).delete()
    return deleted


register_email("notifications/test")
