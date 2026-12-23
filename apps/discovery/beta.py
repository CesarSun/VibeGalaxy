"""Closed beta in numbers (E-F4.7 part 2, D-091): the week's numbers, the exit criteria and how
well each category is covered. The test examples (`vg_examples`) never count."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from typing import Any

from django.db.models import Count, Q, QuerySet
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from apps.catalog import needs as catalog_needs
from apps.catalog.models import Need, Product, ProductNeed
from apps.core import flags
from apps.engagement.models import Recommendation
from apps.events import services as events
from apps.identity.models import Feedback, User
from apps.moderation.models import ModerationCase

EXAMPLES_DOMAIN = "exemplos.invalid"  # e-mails of the test examples; reserved, never delivered
WEEK = timedelta(days=7)
# Exit criteria chosen by the owner (D-091).
GOAL_CREATIONS = 50
GOAL_RETURNING = 30
GOAL_COVERED = 8
PER_CATEGORY = 3
SERIOUS = (ModerationCase.Priority.SECURITY, ModerationCase.Priority.RIGHTS)
OPEN_CASES = (ModerationCase.Status.OPEN, ModerationCase.Status.IN_PROGRESS, ModerationCase.Status.WAITING)

TERMS_REVIEWED = flags.register(
    flags.Flag(
        key="beta_terms_reviewed",
        default=False,
        label=_("Beta: terms reviewed by a lawyer"),
        help=_("Exit criterion of the beta. Turn on once a lawyer has reviewed the legal pages."),
    )
)
HOSTING_DEFINED = flags.register(
    flags.Flag(
        key="beta_hosting_defined",
        default=False,
        label=_("Beta: hosting defined (D-005)"),
        help=_("Exit criterion of the beta. Turn on once the hosting is chosen and paid."),
    )
)


def real_people() -> QuerySet[User]:
    return User.objects.filter(is_active=True, anonymized_at=None).exclude(
        email__iendswith=f"@{EXAMPLES_DOMAIN}"
    )


def real_creations() -> QuerySet[Product]:
    return Product.objects.filter(status=Product.Status.PUBLISHED).exclude(
        submitted_by__email__iendswith=f"@{EXAMPLES_DOMAIN}"
    )


@dataclass(frozen=True)
class Kpi:
    label: Any
    value: int
    note: str


@dataclass(frozen=True)
class Criterion:
    label: Any
    goal: Any
    value: int
    target: int
    help: Any = ""
    yes_no: bool = False

    @property
    def percent(self) -> int:
        if self.target == 0:  # "zero open": done when nothing is open
            return 100 if self.value == 0 else 0
        return min(100, round(100 * self.value / self.target))

    @property
    def done(self) -> bool:
        return self.percent >= 100


@dataclass(frozen=True)
class Coverage:
    key: str
    label: str
    count: int

    @property
    def missing(self) -> int:
        return max(0, PER_CATEGORY - self.count)


def coverage() -> list[Coverage]:
    """Real published creations per category (the main need; games count once, under Games).
    Emptiest first, so the team sees where to add community pages."""
    live = real_creations()
    counts = dict(
        ProductNeed.objects.filter(product__in=live, position=0, need__kind=Need.Kind.NEED)
        .values_list("need_id")
        .annotate(n=Count("product", distinct=True))
    )
    rows = [
        Coverage(need.key, catalog_needs.label(need), int(counts.get(need.pk, 0)))
        for need in Need.objects.filter(kind=Need.Kind.NEED, is_active=True)
    ]
    rows.append(Coverage("games", str(_("Games")), live.filter(format=Product.Format.GAME).count()))
    return sorted(rows, key=lambda row: (row.count, row.label))


def kpis() -> list[Kpi]:
    since = timezone.now() - WEEK
    people = real_people()
    live = real_creations()
    recommendations = Recommendation.objects.filter(status=Recommendation.Status.PUBLISHED).exclude(
        user__email__iendswith=f"@{EXAMPLES_DOMAIN}"
    )
    moods = Feedback.objects.filter(created_at__gte=since).aggregate(
        all=Count("pk"),
        great=Count("pk", filter=Q(mood="great")),
        ok=Count("pk", filter=Q(mood="ok")),
        bad=Count("pk", filter=Q(mood="bad")),
    )
    missed = sum(row.people for row in events.missed_searches(7, limit=1000))
    plus = _("+%(n)s this week")
    return [
        Kpi(_("Accounts"), people.count(), str(plus % {"n": people.filter(date_joined__gte=since).count()})),
        Kpi(
            _("Creations live"), live.count(), str(plus % {"n": live.filter(published_at__gte=since).count()})
        ),
        Kpi(
            _("Recommendations"),
            recommendations.count(),
            str(plus % {"n": recommendations.filter(published_at__gte=since).count()}),
        ),
        Kpi(
            _("Opinions this week"),
            moods["all"],
            f"😍 {moods['great']} · 🙂 {moods['ok']} · 😕 {moods['bad']}",
        ),
        Kpi(_("Searches with no results this week"), missed, ""),
    ]


def returning() -> int:
    """People who came back two weeks in a row. Approximation until there is per-person activity:
    accounts older than 14 days that signed in during the last 7."""
    now = timezone.now()
    return real_people().filter(date_joined__lte=now - 2 * WEEK, last_login__gte=now - WEEK).count()


def criteria() -> list[Criterion]:
    rows = coverage()
    covered = sum(1 for row in rows if row.count >= PER_CATEGORY)
    serious = ModerationCase.objects.filter(priority__in=SERIOUS, status__in=OPEN_CASES).count()
    yes = _("yes or no")
    return [
        Criterion(_("Real creations live"), GOAL_CREATIONS, real_creations().count(), GOAL_CREATIONS),
        Criterion(
            _("People who came back two weeks in a row"),
            GOAL_RETURNING,
            returning(),
            GOAL_RETURNING,
            _("Approximation: accounts older than 14 days that signed in during the last 7."),
        ),
        Criterion(
            _("Categories with %(n)s or more creations") % {"n": PER_CATEGORY},
            _("%(goal)s of %(total)s") % {"goal": GOAL_COVERED, "total": len(rows)},
            covered,
            GOAL_COVERED,
        ),
        Criterion(
            _("Serious problems open"), 0, serious, 0, _("Security and rights cases still in the queue.")
        ),
        Criterion(
            _("Terms reviewed by a lawyer"), yes, int(flags.is_enabled(TERMS_REVIEWED.key)), 1, yes_no=True
        ),
        Criterion(
            _("Hosting defined (D-005)"), yes, int(flags.is_enabled(HOSTING_DEFINED.key)), 1, yes_no=True
        ),
    ]
