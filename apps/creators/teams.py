"""Teams (E-F4.2 part 3, D-081 item 5, D-083).

A team is a profile of its own (name, address, creations). Nobody shows up in a team without
accepting an invitation. The owner and the administrators invite people, edit the profile and
publish; members only show up on the page. Only the owner makes administrators or closes the
team, and each person creates one team at most.
"""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from django.core.cache import cache
from django.db import IntegrityError, transaction
from django.db.models import Case, IntegerField, QuerySet, Value, When
from django.utils import timezone

from apps.audit import services as audit
from apps.creators import services
from apps.creators.models import DISPLAY_NAME_MAX, CreatorMembership, CreatorProfile, TeamInvite
from apps.creators.services import ProfileRefused
from apps.identity.models import User
from apps.notifications.services import send_email

Role = CreatorMembership.Role
MANAGERS = (Role.OWNER, Role.ADMIN)
INVITABLE = (Role.MEMBER, Role.ADMIN)
MAX_PEOPLE = 20  # members and open invitations
INVITES_PER_DAY = 10
DECLINED_REST = timedelta(days=30)  # a "no" is respected for this long


def _record(action: str, team: CreatorProfile, actor_id: int, **data: Any) -> None:
    audit.record(
        f"creator.{action}", target_type=services.TARGET, target_id=team.pk, actor_id=actor_id, data=data
    )


# --- Reading ---------------------------------------------------------------------------------------


def role_of(user: User, team: CreatorProfile) -> str:
    """'' when the person is not in the team."""
    found = CreatorMembership.objects.filter(user=user, profile=team).first()
    return found.role if found is not None else ""


def _in_order(rows: QuerySet[CreatorMembership]) -> QuerySet[CreatorMembership]:
    return rows.alias(
        rank=Case(
            When(role=Role.OWNER, then=Value(0)),
            When(role=Role.ADMIN, then=Value(1)),
            default=Value(2),
            output_field=IntegerField(),
        )
    ).order_by("rank", "created_at", "pk")


def of(user: User) -> QuerySet[CreatorMembership]:
    """The teams this person is in, their own first."""
    return _in_order(
        CreatorMembership.objects.filter(
            user=user, profile__kind=CreatorProfile.Kind.TEAM, profile__status=CreatorProfile.Status.ACTIVE
        ).select_related("profile")
    )


def members(team: CreatorProfile) -> QuerySet[CreatorMembership]:
    return _in_order(
        CreatorMembership.objects.filter(profile=team).select_related("user", "user__personal_profile")
    )


def public_members(team: CreatorProfile) -> list[CreatorProfile]:
    """Who shows up on the public page: only profiles anyone may already open."""
    if team.kind != CreatorProfile.Kind.TEAM:
        return []
    order = [m.user_id for m in members(team)]
    people = {p.personal_user_id: p for p in services.visible().filter(personal_user__in=order)}
    return [people[user_id] for user_id in order if user_id in people]


def invites(team: CreatorProfile) -> QuerySet[TeamInvite]:
    return (
        TeamInvite.objects.filter(profile=team, status=TeamInvite.Status.PENDING)
        .select_related("user", "user__personal_profile")
        .order_by("pk")
    )


def invites_for(user: User) -> QuerySet[TeamInvite]:
    return (
        TeamInvite.objects.filter(
            user=user, status=TeamInvite.Status.PENDING, profile__status=CreatorProfile.Status.ACTIVE
        )
        .select_related("profile")
        .order_by("pk")
    )


def why_not_create(user: User) -> str:
    """'' when this person may create a team. One each (D-083)."""
    if not services.is_complete(services.personal_profile(user)):
        return "profile_first"
    if CreatorMembership.objects.filter(
        user=user, role=Role.OWNER, profile__kind=CreatorProfile.Kind.TEAM
    ).exists():
        return "one_team"
    return ""


# --- Creating ----------------------------------------------------------------------------------------


def create(user: User, name: str, handle: str) -> CreatorProfile:
    name = services.clean_text(name, DISPLAY_NAME_MAX, "display_name", required=True)
    handle = services.normalize_handle(handle)
    try:
        with transaction.atomic():
            User.objects.select_for_update().get(pk=user.pk)  # two clicks never make two teams
            refused = why_not_create(user)
            if refused:
                raise ProfileRefused(refused)
            problem = services.handle_problem(handle)
            if problem:
                raise ProfileRefused(problem, "handle")
            team = CreatorProfile.objects.create(
                kind=CreatorProfile.Kind.TEAM, handle=handle, display_name=name
            )
            CreatorMembership.objects.create(user=user, profile=team, role=Role.OWNER)
            _record("team_created", team, user.pk)
    except IntegrityError as error:  # someone took the same address at the same time
        raise ProfileRefused("taken", "handle") from error
    return team


# --- Invitations -------------------------------------------------------------------------------------


def _locked(team: CreatorProfile) -> CreatorProfile:
    """Everything that changes who is in a team waits in line here."""
    found = (
        CreatorProfile.objects.select_for_update().filter(pk=team.pk, kind=CreatorProfile.Kind.TEAM).first()
    )
    if found is None or found.status != CreatorProfile.Status.ACTIVE:
        raise ProfileRefused("inactive")
    return found


def _allow_invite(user: User) -> bool:
    key = f"creators:invites:{user.pk}"
    cache.add(key, 0, 24 * 3600)
    try:
        return cache.incr(key) <= INVITES_PER_DAY
    except ValueError:  # expired between the two calls
        return True


def _person(handle: str) -> User:
    found, current = services.find_by_handle(handle)
    if found is None and current:
        found, _none = services.find_by_handle(current)
    person = found.personal_user if found is not None else None
    if person is None or not person.is_active:
        raise ProfileRefused("person_not_found", "handle")
    return person


def invite(team: CreatorProfile, handle: str, role: str, *, actor: User) -> TeamInvite:
    with transaction.atomic():
        team = _locked(team)
        mine = role_of(actor, team)
        if mine not in MANAGERS:
            raise ProfileRefused("forbidden")
        if role not in INVITABLE:
            raise ProfileRefused("invalid_role", "role")
        if role == Role.ADMIN and mine != Role.OWNER:
            raise ProfileRefused("owner_only", "role")
        if not handle.strip():
            raise ProfileRefused("required", "handle")
        person = _person(handle)
        if role_of(person, team):
            raise ProfileRefused("already_member", "handle")
        before = TeamInvite.objects.filter(profile=team, user=person).first()
        if before is not None and before.status == TeamInvite.Status.PENDING:
            raise ProfileRefused("already_invited", "handle")
        if before is not None and before.answered_at and before.answered_at > timezone.now() - DECLINED_REST:
            raise ProfileRefused("declined_recently", "handle")
        if members(team).count() + invites(team).count() >= MAX_PEOPLE:
            raise ProfileRefused("team_full", "handle")
        if not _allow_invite(actor):
            raise ProfileRefused("too_many_invites", "handle")
        sent, _created = TeamInvite.objects.update_or_create(
            profile=team,
            user=person,
            defaults={"role": role, "status": TeamInvite.Status.PENDING, "answered_at": None},
        )
        _record("team_invited", team, actor.pk, user=person.pk, role=role)
        send_email(
            "creators/team_invite",
            person.email,
            person.ui_language,
            {"invite_id": sent.pk},
            user_id=person.pk,
        )
    return sent


def cancel_invite(team: CreatorProfile, invite_id: int, *, actor: User) -> None:
    with transaction.atomic():
        team = _locked(team)
        if role_of(actor, team) not in MANAGERS:
            raise ProfileRefused("forbidden")
        found = invites(team).filter(pk=invite_id).first()
        if found is None:
            raise ProfileRefused("changed")
        found.delete()
        _record("team_invite_cancelled", team, actor.pk, user=found.user_id)


def answer(user: User, invite_id: int, *, accept: bool) -> CreatorProfile:
    """Only the invited person answers. Accepting is what puts them in the team."""
    pending = invites_for(user).filter(pk=invite_id).first()
    if pending is None:
        raise ProfileRefused("changed")
    with transaction.atomic():
        team = _locked(pending.profile)
        found = TeamInvite.objects.filter(pk=pending.pk, status=TeamInvite.Status.PENDING).first()
        if found is None:  # cancelled, or answered in another tab
            raise ProfileRefused("changed")
        if accept:
            CreatorMembership.objects.get_or_create(user=user, profile=team, defaults={"role": found.role})
            found.delete()
        else:
            found.status = TeamInvite.Status.DECLINED
            found.answered_at = timezone.now()
            found.save()
        _record("team_joined" if accept else "team_declined", team, user.pk)
    return team


# --- People ------------------------------------------------------------------------------------------


def may_remove(mine: str, other: str) -> bool:
    """The owner removes anyone but themselves; administrators remove members only."""
    return (mine == Role.OWNER and other != Role.OWNER) or (mine == Role.ADMIN and other == Role.MEMBER)


def _member(team: CreatorProfile, membership_id: int) -> CreatorMembership:
    found = CreatorMembership.objects.filter(profile=team, pk=membership_id).first()
    if found is None:
        raise ProfileRefused("changed")
    return found


def set_role(team: CreatorProfile, membership_id: int, role: str, *, actor: User) -> None:
    with transaction.atomic():
        team = _locked(team)
        if role_of(actor, team) != Role.OWNER:
            raise ProfileRefused("owner_only")
        found = _member(team, membership_id)
        if role not in INVITABLE or found.role == Role.OWNER:
            raise ProfileRefused("invalid_role")
        if found.role != role:
            found.role = role
            found.save()
            _record("team_role_changed", team, actor.pk, user=found.user_id, role=role)


def remove(team: CreatorProfile, membership_id: int, *, actor: User) -> None:
    with transaction.atomic():
        team = _locked(team)
        found = _member(team, membership_id)
        if not may_remove(role_of(actor, team), found.role):
            raise ProfileRefused("forbidden")
        found.delete()
        _record("team_member_removed", team, actor.pk, user=found.user_id)


def leave(team: CreatorProfile, *, actor: User) -> None:
    with transaction.atomic():
        team = _locked(team)
        found = CreatorMembership.objects.filter(profile=team, user=actor).first()
        if found is None:
            raise ProfileRefused("changed")
        if found.role == Role.OWNER:
            raise ProfileRefused("owner_stays")
        found.delete()
        _record("team_left", team, actor.pk)


# --- The end of a team ---------------------------------------------------------------------------------


def close(team: CreatorProfile, *, actor: User) -> None:
    """Published creations stay as community pages, the same as when an account is deleted."""
    with transaction.atomic():
        team = _locked(team)
        if role_of(actor, team) != Role.OWNER:
            raise ProfileRefused("owner_only")
        _close(team, actor.pk)


def _close(team: CreatorProfile, actor_id: int) -> None:
    services.team_closing.send(sender=CreatorProfile, profile_id=team.pk)
    CreatorMembership.objects.filter(profile=team).delete()
    TeamInvite.objects.filter(profile=team).delete()
    services.erase(team)
    _record("team_closed", team, actor_id)


def release_account(user_id: int) -> None:
    """The person's account is being deleted. Their team goes to its oldest administrator; with
    none, it closes: a member only agreed to show up, not to answer for the team."""
    TeamInvite.objects.filter(user_id=user_id).delete()
    owned = CreatorProfile.objects.select_for_update(of=("self",)).filter(
        kind=CreatorProfile.Kind.TEAM, memberships__user_id=user_id, memberships__role=Role.OWNER
    )
    for team in owned:
        heir = (
            CreatorMembership.objects.filter(profile=team, role=Role.ADMIN, user__is_active=True)
            .select_related("user")
            .order_by("created_at", "pk")
            .first()
        )
        if heir is None:
            _close(team, user_id)
            continue
        CreatorMembership.objects.filter(profile=team, user_id=user_id).delete()
        heir.role = Role.OWNER
        heir.save()
        _record("team_inherited", team, user_id, user=heir.user_id)
        send_email(
            "creators/team_inherited",
            heir.user.email,
            heir.user.ui_language,
            {"profile_id": team.pk},
            user_id=heir.user_id,
        )
