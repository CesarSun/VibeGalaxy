"""E-F4.2 part 1 screens (D-081): publish, draft, proof, your creations, creation page.

`product` is the only public page here and follows the cache rule: the same for everyone, no
session or user. Everything else needs an account and is never cached.
"""

from __future__ import annotations

import secrets
from typing import Any
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpRequest, HttpResponse, HttpResponseBase
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import get_language, gettext_lazy, pgettext_lazy
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from apps.catalog import links, needs, services, shelves, sources
from apps.catalog.models import (
    CONTENT_LANGUAGES,
    DESCRIPTION_MAX,
    DESCRIPTION_MIN,
    NAME_MAX,
    NEED_OTHER_MAX,
    NOTE_MAX,
    PLATFORMS,
    TAGLINE_MAX,
    DistributionLink,
    Need,
    Product,
    Tri,
)
from apps.core import backoffice, images
from apps.core.http import public_page
from apps.creators import services as creators
from apps.identity.models import User
from apps.integrations import github_connect

ERRORS = {
    "required": gettext_lazy("Fill in this field."),
    "invalid": gettext_lazy("Choose one of the options."),
    "invalid_link": gettext_lazy("Enter a valid link, for example https://example.com."),
    "too_long": gettext_lazy("This text is too long."),
    "too_many_links": gettext_lazy("At most 3 other links."),
    "too_many_drafts": gettext_lazy("You already have 20 drafts. Finish or delete one first."),
    "level": gettext_lazy(
        "Suggesting other people's creations needs a Standard account. You can already publish your own."
    ),
    "duplicate": gettext_lazy("This creation is already on VibeGalaxy."),
    "duplicate_waiting": gettext_lazy("Someone already sent this creation and it is being reviewed."),
    "forbidden": gettext_lazy("You cannot change this creation."),
    "locked": gettext_lazy("This creation can't be changed right now. Reload the page to see where it is."),
    "contested": gettext_lazy(
        "Your contest is being reviewed. You can change the creation after the answer."
    ),
    "incomplete": gettext_lazy("Something is still missing. Check the list."),
    "profile_inactive": gettext_lazy("This profile is suspended."),
    "nothing_to_contest": gettext_lazy("There is nothing to contest."),
    "image_too_big": gettext_lazy("This image is too big. Use one of up to 8 MB."),
    "image_invalid": gettext_lazy("This file is not an image we can read. Use JPG, PNG or WebP."),
    "note_short": gettext_lazy("Tell us a little more, so a person can check it."),
    "too_short": gettext_lazy("Write a little more."),
    "invalid_email": gettext_lazy("Enter a valid e-mail address."),
    "too_many_requests": gettext_lazy("Too many requests in a row. Try again in an hour."),
    "already_asked": gettext_lazy("You already asked for this. We'll answer by e-mail."),
    "not_public": gettext_lazy("This page is not live anymore."),
    "own_item": gettext_lazy("You can't decide about something of your own. Ask another person in the team."),
    "removed_before": gettext_lazy(
        "This creation was taken down and can't be suggested again. Whoever made it can still publish it."
    ),
    "slow_down": gettext_lazy("Too many checks in a row. Try again in an hour."),
    "try_again": gettext_lazy("It didn't work this time. Try again."),
    "github_profile": gettext_lazy(
        "We found no public project in this GitHub profile. Private projects don't show up here. You can "
        "also paste the link of the site."
    ),
    "github_unavailable": gettext_lazy(
        "GitHub didn't answer now. Paste the link of the project itself, or try again in a few minutes."
    ),
    "proof_not_found": gettext_lazy(
        "We opened the page but didn't find the code. Check that it was saved and published, then try "
        "again. Some sites take a few minutes to update."
    ),
    "proof_file_missing": gettext_lazy(
        "We didn't find the file vibegalaxy.txt with the code in the repository. Check the name of the "
        "file, that it is on the main branch and that the repository is public."
    ),
    "proof_unreachable": gettext_lazy(
        "We couldn't open the page. Check that it is online and open to everyone, or use another way below."
    ),
    "github_project": gettext_lazy("Paste the link of the project on GitHub, like github.com/you/project."),
    "github_not_installed": gettext_lazy(
        "GitHub didn't show this project to VibeGalaxy. Install the VibeGalaxy app on it (button below) and "
        "choose the project, then try again."
    ),
    "github_not_admin": gettext_lazy(
        "On GitHub, you don't administer this project. Ask whoever runs it to connect, or use another way "
        "below."
    ),
    "github_no_website": gettext_lazy(
        "The project on GitHub doesn't point to this site. On GitHub, fill in the Website field of the "
        "project with the address of the site (About, gear icon), then try again."
    ),
    "github_denied": gettext_lazy("GitHub didn't authorize the connection. Try again."),
    "github_unreachable": gettext_lazy("GitHub didn't answer now. Try again in a few minutes."),
    "proof_other_site": gettext_lazy(
        "This link leads to another site, so the code there doesn't prove this address. Use the final "
        "address as the main link, or another way below."
    ),
}
# Why a draft could not be filled from GitHub. The draft itself always exists.
GITHUB_DOWN = gettext_lazy(
    "GitHub didn't answer now, so we didn't fill in anything. You can fill it in yourself or try again."
)
GITHUB_NOTES = {
    "not_found": gettext_lazy(
        "GitHub says this project doesn't exist or is private, so nobody but you can open it. Make it "
        "public there, or use the address of its site."
    ),
}
NEED_FIELDS: dict[str, str] = {Need.Kind.NEED: "needs", Need.Kind.GENRE: "genres"}
FORMAT_HELP = {
    "software": gettext_lazy("Runs in the browser, on the computer or on the phone."),
    "file": gettext_lazy("A spreadsheet, template or file people download or copy."),
    "game": gettext_lazy("For any platform."),
    "book": gettext_lazy("An e-book, guide or course in text."),
}
MONEY_HELP = {
    "sells": gettext_lazy("Paste the link: it stands out on your page."),
    "wants": gettext_lazy(
        "Start for free, show it to people and see the interest. We'll tell you when you can sell here."
    ),
    "showcase": gettext_lazy("Perfect. You can change your mind later."),
}
TRI_LABELS = {
    "runs_in_browser": gettext_lazy("Works in the browser"),
    "needs_install": gettext_lazy("Needs to be installed"),
    "needs_signup": gettext_lazy("Requires signing up to use it"),
    "works_offline": gettext_lazy("Works without internet"),
    "open_source": gettext_lazy("Open source"),
    "uses_ai": gettext_lazy("Uses artificial intelligence"),
}
TASKS = {
    "link": (gettext_lazy("Link"), "f-link"),
    "name": (gettext_lazy("Name"), "f-name"),
    "format": (gettext_lazy("What it is"), "f-format"),
    "needs": (gettext_lazy("What it helps with"), "f-needs"),
    "tagline": (gettext_lazy("One line"), "f-tagline"),
    "description": (gettext_lazy("Description in your words"), "f-description"),
    "macros": (gettext_lazy("Say if it has macros"), "f-macros"),
    "sales_url": (gettext_lazy("Link where you sell or receive support"), "f-sales"),
    "profile": (gettext_lazy("Your public name and address"), ""),
}
FILTERS: dict[str, tuple[Any, tuple[str, ...]]] = {
    "all": (pgettext_lazy("creations filter", "All"), ()),
    "drafts": (gettext_lazy("Drafts"), ("draft",)),
    "review": (gettext_lazy("In review"), ("in_review", "queued")),
    "changes": (gettext_lazy("Need changes"), ("rejected",)),
    "published": (pgettext_lazy("creations filter", "Published"), ("published",)),
    "removed": (gettext_lazy("Taken down"), ("removed",)),
}


def _user(request: HttpRequest) -> User:
    if not isinstance(request.user, User):
        raise Http404
    return request.user


def error_text(error: services.PublishRefused) -> str:
    return str(ERRORS.get(error.code, ERRORS["try_again"]))


def _mine(request: HttpRequest, pk: int) -> Product:
    """404 for creations of other people: it doesn't even say that they exist."""
    products = services.managed(_user(request)).select_related("creator", "source")
    return get_object_or_404(products.prefetch_related("translations", "links", "media"), pk=pk)


def _money_options(current: str) -> list[dict[str, Any]]:
    return [
        {"value": value, "label": Product.Money(value).label, "help": text, "checked": value == current}
        for value, text in MONEY_HELP.items()
    ]


# --- Publish: a link and one question ---------------------------------------------------------------


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def start(request: HttpRequest) -> HttpResponseBase:
    user = _user(request)
    creators.ensure_personal_profile(user)
    profiles = list(creators.editable_profiles(user))
    values = {"link": request.GET.get("link", "")[:500], "mine": "yes", "money": "", "sales_url": ""}
    values["profile"] = request.GET.get("as", "")  # "Publish as the team"
    errors: dict[str, str] = {}
    twin: Product | None = None
    if request.method == "POST":
        values = {key: request.POST.get(key, "") for key in ("link", "mine", "money", "sales_url", "profile")}
        profile = values["profile"]
        try:
            pasted = links.parse(values["link"])
            if pasted is not None and (owner := links.github_owner(pasted)):
                rows = sources.choices(owner, actor=user)
                return render(request, "catalog/pick.html", {"rows": rows, "owner": owner, "values": values})
            if values["mine"] not in ("yes", "no"):
                raise services.PublishRefused("invalid", "mine")
            product, created, note = sources.begin(
                user,
                values["link"],
                mine=values["mine"] == "yes",
                money=values["money"],
                sales_url=values["sales_url"],
                profile_id=int(profile) if profile.isdecimal() else None,
                language=get_language() or "en",
            )
        except services.PublishRefused as error:
            errors[error.field or "form"] = error_text(error)
            twin = error.product
        else:
            if created and note:
                messages.success(request, _("Draft created. Now complete the page."))
                messages.warning(request, str(GITHUB_NOTES.get(note, GITHUB_DOWN)))
            elif created:
                messages.success(request, _("Draft created. Now complete the page."))
            else:
                messages.info(request, _("You already had a draft for this link. Continue here."))
            return redirect("catalog:draft", pk=product.pk)
    return render(
        request,
        "catalog/start.html",
        {
            "values": values,
            "errors": errors,
            "twin": twin,
            "money_options": _money_options(values["money"]),
            "profiles": profiles if len(profiles) > 1 else [],
            "can_suggest": services.can_suggest(user),
        },
    )


# --- Draft ---------------------------------------------------------------------------------------------


def posted_needs(request: HttpRequest, fmt: str) -> tuple[tuple[str, ...], str]:
    """Both groups are in the form; the format says which one counts."""
    name = NEED_FIELDS[needs.kind_for(fmt)]
    return tuple(request.POST.getlist(name)), request.POST.get(f"{name}_other", "")


def need_groups(chosen: tuple[str, ...], other: str, fmt: str, *, only: bool = False) -> list[dict[str, Any]]:
    """The question for the form. `only`: just the group of this format."""
    groups = []
    for kind, name in NEED_FIELDS.items():
        mine = kind == needs.kind_for(fmt)
        if only and not mine:
            continue
        values = chosen if mine else ()
        found = [
            {"value": str(need.pk), "label": needs.label(need), "hint": needs.hint(need)}
            for need in needs.options(kind, values)
        ]
        game = kind == Need.Kind.GENRE
        groups.append(
            {
                "name": name,
                "legend": _("What is the genre?") if game else _("What does it help people do?"),
                "show": "" if only else ("format=game" if game else "format!=game"),
                "options": found,
                "examples": any(option["hint"] for option in found),
                "selects": [*values, *[""] * needs.MAX_NEEDS][: needs.MAX_NEEDS],
                "other": other if mine else "",
            }
        )
    return groups


def _changes(request: HttpRequest) -> services.DraftChanges:
    post = request.POST
    language = get_language() or "en"
    chosen, other = posted_needs(request, post.get("format", ""))
    return services.DraftChanges(
        needs=chosen,
        need_other=other,
        # A project with a site has two ready answers; "other" is the field itself.
        link=post.get("link", "") if post.get("lead", "other") == "other" else post["lead"],
        name=post.get("name", ""),
        format=post.get("format", ""),
        tagline=post.get("tagline", ""),
        description=post.get("description", ""),
        language=language,
        stage=post.get("stage", Product.Stage.LAUNCHED),
        price_model=post.get("price_model", Product.Price.UNKNOWN),
        macros=post.get("macros", Tri.UNKNOWN),
        credit=post.get("credit", ""),
        money=post.get("money", ""),
        sales_url=post.get("sales_url", ""),
        extra_links=tuple(post.getlist("extra_links")),
        platforms=tuple(post.getlist("platforms")),
        content_languages=tuple(post.getlist("content_languages")),
        tri={name: post.get(name, Tri.UNKNOWN) for name in services.TRI_FIELDS},
    )


def _stored(product: Product) -> services.DraftChanges:
    text = services.original(product)
    sales = services.link_of(product, DistributionLink.Role.SALES)
    return services.DraftChanges(
        needs=needs.answers(product),
        need_other=product.need_other,
        link=product.official_url,
        name=product.name,
        format=product.format,
        tagline=text.tagline,
        description=text.description,
        stage=product.stage,
        price_model=product.price_model,
        macros=product.format_attrs.get("contains_macros", Tri.UNKNOWN),
        credit=product.creator_credit,
        money=product.money_intent,
        sales_url=sales.url if sales else "",
        extra_links=tuple(
            link.url for link in product.links.all() if link.role == DistributionLink.Role.EXTRA
        ),
        platforms=tuple(product.platforms),
        content_languages=tuple(product.content_languages),
        tri={name: getattr(product, name) for name in services.TRI_FIELDS},
    )


def _prompts(product: Product) -> dict[str, str]:
    """Ready-made requests for the AI that made the site or the repository (D-086)."""
    line = f'<meta name="vibegalaxy" content="{product.proof_code}">'
    return {
        "site_code": _(
            "Add this line inside the <head> of the home page of my site, without changing anything "
            "else, and publish the change: %(line)s It lets VibeGalaxy confirm that the site is mine."
        )
        % {"line": line},
        "repo_file": _(
            "In my repository %(repository)s, create a file called %(file)s in the main folder, on the "
            "main branch, containing only this code: %(code)s Save it and send it to GitHub (commit and "
            "push). It lets VibeGalaxy confirm that the project is mine."
        )
        % {"repository": product.official_url, "file": services.PROOF_FILE, "code": product.proof_code},
    }


def _tasks(product: Product) -> dict[str, Any]:
    pages = {
        "proof": reverse("catalog:proof", args=[product.pk]),
        "profile": f"{reverse('creators:welcome')}?"
        + urlencode({"next": reverse("catalog:next", args=[product.pk])}),
    }
    rows = []
    for task in services.checklist(product):
        label, field = TASKS[task.key]
        draft = reverse("catalog:draft", args=[product.pk])
        rows.append({"label": label, "done": task.done, "url": pages.get(task.key) or f"{draft}#{field}"})
    done = sum(1 for row in rows if row["done"])
    offer = (
        product.publication_mode == Product.Mode.OFFICIAL
        and product.proof_status == Product.ProofStatus.NONE
        and bool(services.proof_methods(product))
    )
    badge = pages["proof"] if offer else ""
    return {"rows": rows, "done": done, "total": len(rows), "ready": done == len(rows), "badge": badge}


BADGE_LATER = "vg_badge_later"


def _offer(
    request: HttpRequest, product: Product, tasks: dict[str, Any] | None, *, later: bool
) -> dict[str, Any]:
    """The Verified badge box (D-093): an invitation while it can be earned, a green strip once won.
    "Not now" hides it on the draft only; Your creations keeps inviting."""
    if services.has_badge(product):
        return {"won": True}
    if not tasks or not tasks["badge"]:
        return {}
    if later and product.pk in request.session.get(BADGE_LATER, []):
        return {}
    draft = reverse("catalog:draft", args=[product.pk])
    return {
        "url": tasks["badge"],
        "github": Product.ProofMethod.GITHUB in services.proof_methods(product),
        "later": f"{draft}?badge=later" if later else "",
    }


def _leads(product: Product, current: str) -> list[dict[str, Any]]:
    """Where "Open" leads, when the project on GitHub also has a site."""
    rows: list[dict[str, Any]] = [dict(row) for row in sources.link_options(product)]
    for row in rows:
        row["checked"] = row["url"] == current
    if rows:
        rows.append({"kind": "other", "url": "other", "checked": not any(r["checked"] for r in rows)})
    return rows


@never_cache
@login_required
@require_GET
def next_step(request: HttpRequest, pk: int) -> HttpResponseBase:
    """Leads to the first thing that is missing, then once to the optional badge (D-086), then to
    the button that sends. "Skip" on the badge page goes straight to that button."""
    product = _mine(request, pk)
    if product.status not in services.EDITABLE or services.contest_state(product) == "contested":
        return redirect("catalog:detail", pk=product.pk)
    tasks = _tasks(product)
    missing = [row["url"] for row in tasks["rows"] if not row["done"]]
    send = reverse("catalog:draft", args=[product.pk]) + "#send"
    return redirect(missing[0] if missing else tasks["badge"] or send)


@never_cache
@login_required
@require_POST
def clear_import(request: HttpRequest, pk: int) -> HttpResponseBase:
    user = _user(request)
    result: HttpResponseBase = _act(
        request,
        pk,
        lambda p: sources.clear(p, actor=user),
        _("Cleared. Fill it in your way."),
        to="catalog:draft",
    )
    return result


def _read_link(request: HttpRequest, product: Product, user: User) -> None:
    """The link is new, or the person asked to try GitHub again."""
    asked = request.POST.get("action") == "github"
    if asked and product.source_id is None:
        note = sources.attach(product, actor=user)
        if note:
            messages.warning(request, str(GITHUB_NOTES.get(note, GITHUB_DOWN)))
        else:
            messages.success(request, _("Filled with public data from GitHub. Check each field."))
    elif product.link_ok is None:
        sources.attach(product, actor=user)
        if product.link_ok is None:
            services.check_link(product)


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def draft(request: HttpRequest, pk: int) -> HttpResponseBase:
    user, product = _user(request), _mine(request, pk)
    if product.status not in services.EDITABLE or services.contest_state(product) == "contested":
        return redirect("catalog:detail", pk=product.pk)
    if request.method == "GET" and request.GET.get("badge") == "later":
        request.session[BADGE_LATER] = sorted({*request.session.get(BADGE_LATER, []), product.pk})[-200:]
        return redirect("catalog:draft", pk=product.pk)
    values = _stored(product)
    errors: dict[str, str] = {}
    twin: Product | None = None
    if request.method == "POST":
        values = _changes(request)
        upload = request.FILES.get("cover")
        try:
            image = services.clean_cover(upload, values.format) if upload else None
            product = services.save_draft(product, values, actor=user)
            if image is not None or request.POST.get("remove_cover"):
                services.set_cover(product, image, actor=user)
            _read_link(request, product, user)
            if request.POST.get("action") == "send":
                services.submit(product, actor=user)
                messages.success(request, _("Sent for review. We'll tell you by e-mail."))
                return redirect("catalog:detail", pk=product.pk)
        except services.PublishRefused as error:
            errors[error.field or "form"] = error_text(error)
            twin = error.product
            product = _mine(request, pk)
        else:
            action = request.POST.get("action")
            if action != "github":
                messages.success(request, _("Draft saved."))
            return redirect("catalog:next" if action == "next" else "catalog:draft", pk=product.pk)
    main_link = links.parse(product.official_url)
    extras = [*values.extra_links, *[""] * services.MAX_EXTRA_LINKS][: services.MAX_EXTRA_LINKS]
    case = services.review_case(product) if product.status == Product.Status.REJECTED else None
    return render(
        request,
        "catalog/draft.html",
        {
            "product": product,
            "values": values,
            "errors": errors,
            "twin": twin,
            "case": case,
            "official": product.publication_mode == Product.Mode.OFFICIAL,
            "tasks": (tasks := _tasks(product)),
            "offer": _offer(request, product, tasks, later=True),
            "leads": _leads(product, values.link),
            "github": product.source.data if product.source else None,
            "on_github": main_link is not None and links.github_repository(main_link) is not None,
            "tagline_fits": bool(product.source and len(product.source.data["description"]) <= TAGLINE_MAX),
            "card": services.card(product),
            "has_cover": bool(services.cover_url(product)),
            "extras": extras,
            "formats": [
                {"value": v, "label": label, "help": FORMAT_HELP[v], "checked": v == values.format}
                for v, label in Product.Format.choices
            ],
            "need_groups": need_groups(values.needs, values.need_other, values.format),
            "need_other_max": NEED_OTHER_MAX,
            "money_options": _money_options(values.money),
            "prices": Product.Price.choices,
            "stages": Product.Stage.choices,
            "platforms": list(PLATFORMS.items()),
            "languages": list(CONTENT_LANGUAGES.items()),
            "tri_choices": Tri.choices,
            "tri_fields": [
                {"name": name, "label": label, "value": values.tri.get(name, Tri.UNKNOWN)}
                for name, label in TRI_LABELS.items()
            ],
            "macro_choices": [c for c in Tri.choices if c[0] != Tri.NOT_APPLICABLE],
            "name_max": NAME_MAX,
            "tagline_max": TAGLINE_MAX,
            "description_min": DESCRIPTION_MIN,
            "description_max": DESCRIPTION_MAX,
        },
    )


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def proof(request: HttpRequest, pk: int) -> HttpResponseBase:
    user, product = _user(request), _mine(request, pk)
    if product.status not in services.EDITABLE or product.publication_mode != Product.Mode.OFFICIAL:
        return redirect("catalog:detail", pk=product.pk)
    chosen, note = "", ""
    errors: dict[str, str] = {}
    if request.method == "POST":
        chosen, note = request.POST.get("method", ""), request.POST.get("note", "")
        try:
            if chosen in (Product.ProofMethod.SITE_CODE, Product.ProofMethod.REPO_FILE):
                services.check_proof(product, chosen, actor=user)
            else:
                services.ask_proof_review(product, chosen, note, actor=user)
                messages.success(request, _("Noted. A person will check it during the review."))
        except services.PublishRefused as error:
            errors["proof"] = error_text(error)
            product = _mine(request, pk)
        else:
            if services.has_badge(_mine(request, pk)):
                return redirect("catalog:proof", pk=product.pk)  # the celebration (D-093)
            return redirect("catalog:next", pk=product.pk)
    every = services.proof_methods(product)
    methods = [m for m in every if m != Product.ProofMethod.GITHUB]
    return render(
        request,
        "catalog/proof.html",
        {
            "product": product,
            "won": services.has_badge(product),
            "suggested": methods[0] if methods else "",
            "private": not methods,
            "prompts": _prompts(product),
            "others": methods[1:],
            "chosen": chosen,
            "note": note or product.proof_note,
            "errors": errors,
            "proof_file": services.PROOF_FILE,
            "note_max": NOTE_MAX,
            "github": Product.ProofMethod.GITHUB in every,
            "github_project": _github_project(product),
            "github_install": request.session.get("vg_github_install") == product.pk,
        },
    )


# --- Connect with GitHub (D-086) -------------------------------------------------


def _github_project(product: Product) -> str:
    """The project of a GitHub link ("" for a site: the person pastes it)."""
    link = links.parse(product.official_url)
    found = links.github_repository(link) if link is not None else None
    return "/".join(found) if found else ""


GITHUB_SESSION = "vg_github_connect"


@never_cache
@login_required
@require_POST
def proof_github(request: HttpRequest, pk: int) -> HttpResponseBase:
    """Leaves for GitHub. What to check on the way back stays in the session, with a one-time key."""
    user, product = _user(request), _mine(request, pk)
    if Product.ProofMethod.GITHUB not in services.proof_methods(product):
        return redirect("catalog:proof", pk=product.pk)
    try:
        project = services.github_project_for(product, request.POST.get("repo", ""))
    except services.PublishRefused as error:
        messages.error(request, error_text(error))
        return redirect("catalog:proof", pk=product.pk)
    state = secrets.token_urlsafe(24)
    request.session[GITHUB_SESSION] = {
        "state": state,
        "product": product.pk,
        "project": project,
        "back": reverse("catalog:proof", kwargs={"pk": product.pk}),
        "user": user.pk,
    }
    callback = request.build_absolute_uri(reverse("github_callback"))
    if request.POST.get("install") == "1":
        return redirect(github_connect.install_url(state))
    return redirect(github_connect.authorize_url(state, callback))


@never_cache
@login_required
@require_GET
def github_callback(request: HttpRequest) -> HttpResponseBase:
    """GitHub sends the person back here (after authorizing, or after installing the app)."""
    pending = request.session.pop(GITHUB_SESSION, None)
    if not isinstance(pending, dict) or not secrets.compare_digest(
        str(pending.get("state", "")), request.GET.get("state", "")
    ):
        raise Http404
    user = _user(request)
    if pending.get("user") != user.pk:
        raise Http404
    product = _mine(request, int(pending["product"]))
    code = request.GET.get("code", "")
    try:
        if not code:
            raise github_connect.ConnectRefused("denied")
        found = github_connect.access(code, request.build_absolute_uri(reverse("github_callback")))
        services.prove_with_github(product, str(pending["project"]), found, actor=user)
    except github_connect.ConnectRefused as error:
        messages.error(
            request, ERRORS["github_unreachable" if error.code == "unreachable" else "github_denied"]
        )
    except services.PublishRefused as error:
        if error.code == "github_not_installed" and not pending.get("installing"):
            # First time: straight to the installation, no error on the way (D-093). Only once.
            state = secrets.token_urlsafe(24)
            request.session[GITHUB_SESSION] = pending | {"state": state, "installing": True}
            return redirect(github_connect.install_url(state))
        messages.error(request, error_text(error))
        if error.code == "github_not_installed":
            request.session["vg_github_install"] = product.pk
    else:
        product.refresh_from_db()
        request.session.pop("vg_github_install", None)
        if services.has_badge(product):
            return redirect("catalog:proof", pk=product.pk)  # the celebration (D-093)
        messages.success(request, _("Connected. A person confirms the site during the review."))
        return redirect("catalog:next", pk=product.pk)
    return redirect(str(pending["back"]))


# --- Your creations ------------------------------------------------------------


def _list_context(request: HttpRequest, selected: Product | None) -> dict[str, Any]:
    products = list(
        services.managed(_user(request)).select_related("creator").prefetch_related("translations")
    )
    key = request.GET.get("f", "all")
    if key not in FILTERS:
        key = "all"

    def group(statuses: tuple[str, ...]) -> list[Product]:
        return [p for p in products if not statuses or p.status in statuses]

    reach = services.numbers([p.pk for p in products if p.status == Product.Status.PUBLISHED])
    for p in products:
        p.reach = reach.get(p.pk)  # type: ignore[attr-defined]  # (views, clicks) in 30 days, if live
    return {
        "products": group(FILTERS[key][1]),
        "filter": key,
        "filters": [
            {"key": k, "label": label, "count": len(group(statuses))}
            for k, (label, statuses) in FILTERS.items()
            if k != "removed" or group(statuses)
        ],
        "selected": selected,
    }


@never_cache
@login_required
@require_GET
def mine(request: HttpRequest) -> HttpResponse:
    return render(request, "catalog/mine.html", _list_context(request, None))


@never_cache
@login_required
@require_GET
def detail(request: HttpRequest, pk: int) -> HttpResponse:
    product = _mine(request, pk)
    status = Product.Status
    sent = product.status not in (status.DRAFT,)
    removed = product.status == status.REMOVED
    decided = removed or product.status in (status.PUBLISHED, status.REJECTED, status.HIDDEN)
    context = _list_context(request, product)
    context |= {
        "tasks": (tasks := _tasks(product) if product.status in services.EDITABLE else None),
        "offer": _offer(request, product, tasks, later=False),
        "reach": services.numbers([product.pk]).get(product.pk)
        if product.status == status.PUBLISHED
        else None,
        "steps": [
            {"label": _("Draft"), "done": sent, "now": not sent},
            {"label": _("Sent"), "done": sent, "now": False},
            {"label": _("A person reviews it"), "done": decided, "now": sent and not decided},
            {
                "label": _("Published") if product.status != status.REJECTED else _("Needs changes"),
                "done": removed or product.status == status.PUBLISHED,
                "now": product.status == status.REJECTED,
            },
            *([{"label": _("Taken down"), "done": False, "now": True}] if removed else []),
        ],
        "case": services.review_case(product) if product.status == status.REJECTED else None,
        "removal": services.removal_case(product),
        "contest": services.contest_state(product),
        "official": product.publication_mode == Product.Mode.OFFICIAL,
        "money_options": [o for o in _money_options(product.money_intent) if o["value"] != "sells"],
    }
    return render(request, "catalog/mine.html", context)


def _act(request: HttpRequest, pk: int, action: Any, done: str, *, to: str = "catalog:detail") -> Any:
    product = _mine(request, pk)
    try:
        action(product)
    except services.PublishRefused as error:
        messages.error(request, error_text(error))
        return redirect("catalog:detail", pk=pk)
    messages.success(request, done)
    return redirect(to) if to == "catalog:mine" else redirect(to, pk=pk)


@never_cache
@login_required
@require_POST
def submit(request: HttpRequest, pk: int) -> HttpResponseBase:
    user = _user(request)
    done = _("Sent for review. We'll tell you by e-mail.")
    result: HttpResponseBase = _act(request, pk, lambda p: services.submit(p, actor=user), done)
    return result


@never_cache
@login_required
@require_POST
def withdraw(request: HttpRequest, pk: int) -> HttpResponseBase:
    user = _user(request)
    done = _("It is a draft again. Change what you need and send it when ready.")
    result: HttpResponseBase = _act(
        request, pk, lambda p: services.withdraw(p, actor=user), done, to="catalog:draft"
    )
    return result


@never_cache
@login_required
@require_POST
def delete(request: HttpRequest, pk: int) -> HttpResponseBase:
    user = _user(request)
    if request.POST.get("confirm") != "yes":
        messages.error(request, _("Tick the box to confirm."))
        return redirect("catalog:detail", pk=pk)
    result: HttpResponseBase = _act(
        request, pk, lambda p: services.delete_draft(p, actor=user), _("Draft deleted."), to="catalog:mine"
    )
    return result


@never_cache
@login_required
@require_POST
def contest(request: HttpRequest, pk: int) -> HttpResponseBase:
    user, text = _user(request), request.POST.get("text", "")
    done = _("Contest sent. A person will review it and you will be told the result.")
    result: HttpResponseBase = _act(request, pk, lambda p: services.contest(p, text, actor=user), done)
    return result


@never_cache
@login_required
@require_POST
def money(request: HttpRequest, pk: int) -> HttpResponseBase:
    user, answer = _user(request), request.POST.get("money", "")
    result: HttpResponseBase = _act(
        request, pk, lambda p: services.set_money(p, answer, actor=user), _("Answer saved.")
    )
    return result


# --- The page itself ------------------------------------------------------------


def _destination(link: DistributionLink) -> str:
    if link.kind == "github" and link.url.endswith("/releases/latest"):
        return _("Download on GitHub")
    return creators.link_label({"kind": link.kind, "url": link.url})


def _page(product: Product) -> dict[str, Any]:
    text = services.original(product)
    main = services.link_of(product, DistributionLink.Role.PRIMARY)
    sales = services.link_of(product, DistributionLink.Role.SALES)
    creator = product.creator
    visible = creator is not None and creators.visible().filter(pk=creator.pk).exists()
    official = product.publication_mode == Product.Mode.OFFICIAL
    macros = product.format_attrs.get("contains_macros")
    if product.format == Product.Format.FILE:
        macros_text = Tri(macros).label if macros in (Tri.YES, Tri.NO) else None
    else:
        macros_text = Tri.NOT_APPLICABLE.label
    team = not official and services.by_team(product)
    if official and creator:
        by = {"value": creator.display_name}
    else:
        by = {"value": _("VibeGalaxy team") if team else _("A VibeGalaxy user")}
    verified = services.has_badge(product)
    by["note"] = (
        _("not the creator") if not official else _("the creator, verified") if verified else _("the creator")
    )
    price = product.get_price_model_display() if product.price_model != Product.Price.UNKNOWN else None
    works = creators.works_of([creator], limit=5).get(creator.pk, []) if creator and visible else []
    url = reverse("catalog:product", args=[product.slug]) if product.slug else ""
    return {
        "product": product,
        "text": text,
        "card": services.card(product),
        "official": official,
        "verified": verified,
        "team": team,
        "creator": creator,
        "creator_url": reverse("creators:profile", args=[creator.handle]) if creator and visible else "",
        "main": {"url": product.official_url, "to": _destination(main) if main else product.official_host},
        "sales": {"url": sales.url, "to": _destination(sales)} if sales else None,
        "extras": [
            {"url": link.url, "to": _destination(link)}
            for link in product.links.all()
            if link.role == DistributionLink.Role.EXTRA
        ],
        "trust": {
            "published_by": by,
            "leads_to": product.official_host,
            "price": price,
            "works_on": ", ".join(str(PLATFORMS[key]) for key in product.platforms if key in PLATFORMS),
            "macros": macros_text,
            "updated": None,
        },
        "helps": needs.names_of(product),
        "github": sources.box(product),
        "attributes": [
            {"label": label, "value": Tri(getattr(product, name)).label}
            for name, label in TRI_LABELS.items()
            if getattr(product, name) in (Tri.YES, Tri.NO)
        ],
        "languages": ", ".join(
            CONTENT_LANGUAGES[key] for key in product.content_languages if key in CONTENT_LANGUAGES
        ),
        "more": [work for work in works if work["url"] != url][:4],
    }


@public_page
@require_GET
def product(request: HttpRequest, slug: str) -> HttpResponseBase:
    products = services.public().select_related("creator", "source")
    found = products.prefetch_related("translations", "links", "media").filter(slug=slug).first()
    if found is None:
        # A page taken down says so, without repeating what was there.
        gone = get_object_or_404(
            Product, slug=slug, status__in=[Product.Status.REMOVED, Product.Status.HIDDEN]
        )
        paused = gone.status == Product.Status.HIDDEN  # quarantine: may come back
        return render(request, "catalog/removed.html", {"paused": paused}, status=404 if paused else 410)
    ask = reverse("catalog:ask", args=[slug])
    links = {"fix_url": f"{ask}?about=fix", "remove_url": f"{ask}?about=remove", "ask_url": ask}
    page = _page(found)
    # Leaving for the creation goes through /go/, which counts the click (docs/04-arquitetura.md §8).
    go = reverse("discovery:go", args=[slug])
    page["main"] = {**page["main"], "url": go}
    if page["sales"]:
        page["sales"] = {**page["sales"], "url": f"{go}?to=sales"}
    near = shelves.related(found)
    titles = {"similar": _("Similar creations"), "category": _("More in the category")}
    page["related"] = {"title": titles[near.key], "cards": near.cards} if near else None
    page["public"] = True  # actions for visitors (save, recommend); not in the preview
    page["share_image"] = reverse("catalog:share_image", args=[slug]) if services.cover_url(found) else ""
    return render(request, "catalog/product.html", page | links | services.page_extras(found))


@public_page
@require_GET
def share_image(request: HttpRequest, slug: str) -> HttpResponse:
    """The cover as JPEG for link previews (D-095); WebP is not read everywhere."""
    found = services.for_cards(services.public()).filter(slug=slug).first()
    media = next((m for m in found.media.all() if m.position == 0), None) if found else None
    if media is None:
        raise Http404
    with media.file.open("rb") as stored:
        picture = images.share_jpeg(stored.read())
    return HttpResponse(picture, content_type="image/jpeg")


@never_cache
@login_required
@require_GET
def preview(request: HttpRequest, pk: int) -> HttpResponse:
    """The page as it will look, for its people and for the team that reviews it."""
    user = _user(request)
    products = Product.objects.select_related("creator", "source")
    if not backoffice.can(user, "moderate"):
        products = services.managed(user).select_related("creator", "source")
    elif not services.managed(user).filter(pk=pk).exists():
        products = products.exclude(status=Product.Status.DRAFT)  # the team only sees what was sent
    found = get_object_or_404(products.prefetch_related("translations", "links", "media"), pk=pk)
    return render(request, "catalog/preview.html", _page(found))
