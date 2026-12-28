"""D-092 part 1: "Talk to the maker" by e-mail, the switch, "This is spam" and the team queue."""

# ruff: noqa: F811 - pytest fixtures imported from test_publish

from __future__ import annotations

from datetime import timedelta

import pytest
from django.test import Client
from django.utils import timezone

from apps.catalog.models import Product
from apps.catalog.tests.test_publish import ana, html_of, live, moderator  # noqa: F401 - fixtures
from apps.creators.models import CreatorProfile
from apps.creators.tests.test_profiles import account, client_for, named, url
from apps.identity.models import User
from apps.identity.services import delete_account, export_account
from apps.messaging import services
from apps.messaging.models import ContactMessage, Conversation, MessagingBlock
from apps.moderation import services as moderation
from apps.moderation.models import ModerationCase
from apps.notifications.models import EmailOutbox
from apps.notifications.services import render

pytestmark = pytest.mark.django_db
FETCH = {"X-Requested-With": "fetch"}
TEXT = "Oi! A Agenda funciona sem internet?"


def writer(email: str = "joao@example.test", handle: str = "joao") -> User:
    user = account(email)
    named(user, "João Silva", handle)
    return user


@pytest.fixture
def work(ana: User, moderator: User) -> Product:
    return live(ana, moderator)


def test_message_goes_by_email_without_addresses(ana: User, work: Product) -> None:
    joao = writer()
    page = client_for(joao)
    answer = page.post(
        url("messaging:contact", "analima") + f"?from={work.slug}",
        {"topic": "question", "text": TEXT, "channel": "email"},
        headers=FETCH,
    ).json()
    assert answer["ok"] is True
    message = ContactMessage.objects.get()
    assert (message.sender, message.product, message.topic) == (joao, work, "question")
    row = EmailOutbox.objects.get(template="messaging/contact")
    assert row.to_address == ana.email
    assert "joao@example.test" not in str(row.context)  # only ids are stored
    email = render(row)
    assert email.reply_to == [joao.email]  # "Reply" goes straight to João
    assert TEXT in email.body
    assert work.name in email.subject
    assert "/messages/spam/" in email.body
    assert "#contact" in email.body
    assert ana.email not in email.body


def test_buttons_follow_the_switch(ana: User, work: Product) -> None:
    profile = html_of(Client().get(url("creators:profile", "analima")))
    product = html_of(Client().get(url("catalog:product", work.slug)))
    assert "Talk to the maker" in profile
    assert 'id="vg-contact"' in profile
    assert 'value="partnership"' in profile  # the dialog has the topics
    assert "Here on VibeGalaxy" in profile  # both ways are on: the person chooses
    assert f"?from={work.slug}" in product
    page = client_for(ana)
    page.post(url("creators:edit"), {"action": "contact"})  # unchecked box = off
    assert CreatorProfile.objects.get(personal_user=ana).contact_by_email is False
    assert "Talk to the maker" not in html_of(Client().get(url("creators:profile", "analima")))
    with pytest.raises(services.MessageRefused) as error:
        services.send(writer(), CreatorProfile.objects.get(personal_user=ana), "idea", TEXT)
    assert error.value.code == "closed"


def test_signed_out_goes_to_sign_in_and_the_page_works_without_script(ana: User) -> None:
    address = url("messaging:contact", "analima")
    assert Client().get(address)["Location"].startswith(url("account_login"))
    page = client_for(writer())
    assert "What is it about?" in html_of(page.get(address))
    done = html_of(page.post(address, {"topic": "idea", "text": TEXT, "channel": "email"}))
    assert "Sent." in done
    again = html_of(page.get(address))
    assert "already wrote to this creator today" in again


def test_refusals(ana: User) -> None:
    profile = CreatorProfile.objects.get(personal_user=ana)
    joao = writer()
    cases = [
        (ana, "question", TEXT, "own"),
        (joao, "other", TEXT, "topic"),
        (joao, "question", "curto", "short"),
        (joao, "question", "x" * 1001, "long"),
    ]
    for user, topic, text, code in cases:
        with pytest.raises(services.MessageRefused) as error:
            services.send(user, profile, topic, text)
        assert error.value.code == code
    moderation.add_blocked("term", "cassino", actor_id=ana.pk)
    with pytest.raises(services.MessageRefused) as error:
        services.send(joao, profile, "question", "Venha jogar no cassino agora mesmo")
    assert error.value.code == "blocked_words"


def test_daily_limit(ana: User) -> None:
    joao = writer()
    for n in range(services.PER_DAY):
        other = account(f"c{n}@example.test")
        named(other, f"Criador {n}", f"criador{n}")
        services.send(joao, CreatorProfile.objects.get(personal_user=other), "idea", TEXT)
    with pytest.raises(services.MessageRefused) as error:
        services.send(joao, CreatorProfile.objects.get(personal_user=ana), "idea", TEXT)
    assert error.value.code == "limit"


def test_spam_report_reaches_the_queue_and_blocks(ana: User, moderator: User) -> None:
    joao = writer()
    message = services.send(joao, CreatorProfile.objects.get(personal_user=ana), "partnership", TEXT)
    link = url("messaging:spam", services.spam_token(message, ana.pk))
    assert TEXT in html_of(Client().get(link))
    assert "Thank you" in html_of(Client().post(link))
    assert "expired" in html_of(Client().get(url("messaging:spam", "not-a-token")))
    case = moderation.queue().get(target_type=services.TARGET)
    assert case.kind == ModerationCase.Kind.MESSAGE
    shown = moderation.present(case)
    assert (shown.approve_label, shown.reject_label) == ("It is not spam", "Block messages from this account")
    moderation.decide(case, "reject", "spam", actor_id=moderator.pk)
    assert MessagingBlock.objects.filter(user=joao).exists()
    other = account("c@example.test")
    named(other, "Carla", "carla")
    with pytest.raises(services.MessageRefused) as error:
        services.send(joao, CreatorProfile.objects.get(personal_user=other), "idea", TEXT)
    assert error.value.code == "blocked"


def test_team_messages_go_to_owner_and_admins(ana: User) -> None:
    from apps.creators import teams

    team = teams.create(ana, "Estúdio Lima", "estudiolima")
    assert services.recipients(team) == [ana]
    services.send(writer(), team, "partnership", TEXT)
    email = render(EmailOutbox.objects.get(template="messaging/contact"))
    assert "Estúdio Lima" in email.body
    assert "/teams/" in email.body


def test_account_lifecycle_and_cleaning(ana: User) -> None:
    joao = writer()
    profile = CreatorProfile.objects.get(personal_user=ana)
    services.send(joao, profile, "question", TEXT)
    assert export_account(joao)["messages_sent"][0]["text"] == TEXT
    old = services.send(writer("d@example.test", "duda"), profile, "idea", TEXT)
    ContactMessage.objects.filter(pk=old.pk).update(created_at=timezone.now() - timedelta(days=91))
    assert services.clean_up() == 1
    delete_account(joao)
    assert not ContactMessage.objects.exists()


# --- Part 2: conversations on VibeGalaxy ------------------------------------------------------------


def test_conversation_by_default_without_any_email_shown(ana: User, work: Product) -> None:
    joao = writer()
    page = client_for(joao)
    answer = page.post(
        url("messaging:contact", "analima") + f"?from={work.slug}",
        {"topic": "question", "text": TEXT},
        headers=FETCH,
    ).json()
    talk = Conversation.objects.get()
    assert answer["url"] == url("messaging:conversation", talk.pk)
    assert (talk.starter, talk.product) == (joao, work)
    notice = render(EmailOutbox.objects.get(template="messaging/conversation"))
    assert notice.to == [ana.email]
    assert TEXT not in notice.body  # the text stays on the site
    assert url("messaging:conversation", talk.pk) in notice.body
    assert not notice.reply_to
    assert "#contact" in notice.body  # the creator side may turn them off
    # Ana sees it as new, opens it, answers; João gets one notice.
    assert services.unread_count(ana) == 1
    box = client_for(ana)
    assert box.get("/me/").json()["unread_talks"] == 1  # the dot on the Profile tab
    html = html_of(box.get(url("messaging:conversation", talk.pk)))
    assert TEXT in html
    assert "João Silva" in html
    assert joao.email not in html
    assert services.unread_count(ana) == 0
    box.post(url("messaging:conversation", talk.pk), {"text": "Funciona sim, sem internet."})
    assert services.unread_count(joao) == 1
    reply_notice = EmailOutbox.objects.filter(template="messaging/conversation", to_address=joao.email)
    assert reply_notice.count() == 1
    assert "#contact" not in render(reply_notice.get()).body
    # A second answer while João has not read: no second e-mail.
    box.post(url("messaging:conversation", talk.pk), {"text": "E sincroniza quando volta."})
    assert reply_notice.count() == 1
    assert "Funciona sim" in html_of(page.get(url("messaging:conversation", talk.pk)))


def test_only_the_two_sides_read(ana: User) -> None:
    talk = services.start(writer(), CreatorProfile.objects.get(personal_user=ana), "idea", TEXT)
    stranger = client_for(writer("e@example.test", "estranho"))
    assert stranger.get(url("messaging:conversation", talk.pk)).status_code == 404
    assert stranger.post(url("messaging:conversation", talk.pk), {"text": TEXT}).status_code == 404
    assert Client().get(url("messaging:conversations"))["Location"].startswith(url("account_login"))


def test_switches_choose_the_ways(ana: User) -> None:
    profile = CreatorProfile.objects.get(personal_user=ana)
    client_for(ana).post(url("creators:edit"), {"action": "contact", "by_email": "on"})
    profile.refresh_from_db()
    assert services.channels(profile) == ["email"]
    with pytest.raises(services.MessageRefused) as error:
        services.start(writer(), profile, "idea", TEXT)
    assert error.value.code == "closed"
    html = html_of(Client().get(url("creators:profile", "analima")))
    assert "Here on VibeGalaxy" not in html
    assert 'name="channel" value="email"' in html


def test_reporting_a_conversation_message(ana: User, moderator: User) -> None:
    joao = writer()
    talk = services.start(joao, CreatorProfile.objects.get(personal_user=ana), "partnership", TEXT)
    first = talk.messages.get()
    client_for(ana).post(url("messaging:report", talk.pk, first.pk))
    case = moderation.queue().get(target_type=services.TALK)
    assert TEXT in [fact.value for fact in moderation.present(case).texts]
    with pytest.raises(services.MessageRefused):
        services.report_talk(first, joao)  # not your own message
    moderation.decide(case, "reject", "spam", actor_id=moderator.pk)
    with pytest.raises(services.MessageRefused) as error:
        services.reply(joao, talk, "Mais uma mensagem aqui")
    assert error.value.code == "blocked"


def test_conversations_follow_the_account(ana: User) -> None:
    joao = writer()
    talk = services.start(joao, CreatorProfile.objects.get(personal_user=ana), "question", TEXT)
    services.reply(ana, talk, "Resposta da Ana aqui.")
    assert export_account(ana)["conversation_messages"][0]["text"] == "Resposta da Ana aqui."
    assert "Conversations" in html_of(client_for(joao).get(url("identity:account")))
    delete_account(joao)
    assert not Conversation.objects.exists()
