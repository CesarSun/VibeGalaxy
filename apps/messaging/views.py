""" "Talk to the maker" (D-092).

The profile and creation pages come from the cache and carry no form token: the page script
opens the dialog for signed-in people and sends it with the token of their cookie. Signed out,
or without the script, the button leads here (after signing in).
"""

from __future__ import annotations

from django.contrib import messages as django_messages
from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpRequest, HttpResponseBase, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from apps.catalog import services as catalog
from apps.creators import services as creators
from apps.identity.models import User
from apps.messaging import services
from apps.messaging.models import ContactMessage, Conversation, ConversationMessage


def _user(request: HttpRequest) -> User:
    if not isinstance(request.user, User):
        raise TypeError("signed-in user expected")
    return request.user


def _fetch(request: HttpRequest) -> bool:
    return request.headers.get("X-Requested-With") == "fetch"


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def contact(request: HttpRequest, handle: str) -> HttpResponseBase:
    profile, _old = creators.find_by_handle(handle)
    if profile is None:
        raise Http404
    user = _user(request)
    data = request.POST if request.method == "POST" else request.GET
    slug = data.get("from") or request.GET.get("from", "")
    product = catalog.public().filter(slug=slug).first() if slug else None
    values: dict[str, str] = {
        "topic": data.get("topic") or "",
        "text": data.get("text") or "",
        "from": (product.slug or "") if product else "",
        "channel": data.get("channel") or "",
    }
    ways = services.channels(profile)
    if values["channel"] not in ways:
        values["channel"] = ways[0] if ways else ""
    context = {
        "profile": profile,
        "product": product,
        "values": values,
        "topics": ContactMessage.Topic.choices,
        "ways": ways,
        "sent": "",
        "refused": "",
        "error": "",
    }
    if request.method == "POST":
        talk_url = ""
        try:
            if values["channel"] == "site":
                talk = services.start(user, profile, values["topic"], values["text"], product)
                talk_url = reverse("messaging:conversation", args=[talk.pk])
            else:
                services.send(user, profile, values["topic"], values["text"], product)
        except services.MessageRefused as error:
            text = services.error_text(error)
            if _fetch(request):
                return JsonResponse({"ok": False, "message": text}, status=400)
            context["error"] = text
        else:
            if talk_url:
                text = _("Sent. The conversation is in Profile → Conversations.")
            else:
                text = _("Sent. %(name)s will receive it by e-mail.") % {"name": profile.display_name}
            if _fetch(request):
                return JsonResponse({"ok": True, "message": text, "url": talk_url})
            if talk_url:
                return redirect(talk_url)
            context["sent"] = text
    elif reason := services.why_not(user, profile):
        context["refused"] = services.error_text(services.MessageRefused(reason))
    return render(request, "messaging/contact.html", context)


@never_cache
@require_http_methods(["GET", "POST"])
def spam(request: HttpRequest, token: str) -> HttpResponseBase:
    """From the e-mail: the reader confirms, then the team decides. The signed link is the proof."""
    found = services.from_token(token)
    message, reader = found if found is not None else (None, 0)
    done = message is not None and message.reported_at is not None
    if request.method == "POST" and message is not None:
        services.report_spam(message, reader)
        done = True
    return render(request, "messaging/spam.html", {"message": message, "done": done})


# --- Conversations (part 2) -------------------------------------------------------------------------


def _rows(user: User, talks: list[Conversation]) -> list[dict[str, object]]:
    news = services.unread(user, talks)
    rows = []
    for talk in talks:
        creator_side = talk.starter_id != user.pk
        other = services.starter_name(talk) if creator_side else talk.profile.display_name
        rows.append({"talk": talk, "other": other, "new": talk.pk in news, "as_team": creator_side})
    return rows


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def conversations(request: HttpRequest, pk: int | None = None) -> HttpResponseBase:
    """Profile → Conversations: the list, and the open conversation with its answer box."""
    user = _user(request)
    talk = (
        get_object_or_404(Conversation.objects.select_related("profile", "starter", "product"), pk=pk)
        if pk
        else None
    )
    if talk is not None and not services.may_read(user, talk):
        raise Http404
    error = ""
    if request.method == "POST" and talk is not None:
        try:
            services.reply(user, talk, request.POST.get("text", ""))
        except services.MessageRefused as refused:
            error = services.error_text(refused)
        else:
            return redirect(reverse("messaging:conversation", args=[talk.pk]) + "#last")
    talks = list(services.mine(user)[:100])
    messages_list = services.open_for(user, talk) if talk is not None else []
    return render(
        request,
        "messaging/conversations.html",
        {
            "rows": _rows(user, talks),
            "talk": talk,
            "other": (
                services.starter_name(talk) if talk.starter_id != user.pk else talk.profile.display_name
            )
            if talk is not None
            else "",
            "talk_messages": messages_list,
            "error": error,
            "text": request.POST.get("text", "") if error else "",
            "nav": "perfil",
        },
    )


@never_cache
@login_required
@require_http_methods(["POST"])
def report(request: HttpRequest, pk: int, message_id: int) -> HttpResponseBase:
    user = _user(request)
    message = get_object_or_404(
        ConversationMessage.objects.select_related("conversation"), pk=message_id, conversation_id=pk
    )
    try:
        services.report_talk(message, user)
    except services.MessageRefused as refused:
        raise Http404 from refused
    django_messages.success(request, _("Thank you. The team will look at this message."))
    return redirect(reverse("messaging:conversation", args=[pk]))
