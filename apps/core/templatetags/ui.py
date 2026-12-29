"""Design system helpers for templates (E-F3.4)."""

from __future__ import annotations

import hashlib
import itertools
import re
from collections.abc import Mapping
from typing import Any

from django import template
from django.conf import settings
from django.templatetags.static import static
from django.utils.html import format_html
from django.utils.safestring import SafeString
from django.utils.translation import gettext_lazy as _

from apps.core.covers import cover_svg

register = template.Library()
_NAME = re.compile(r"[a-z0-9-]+")
_SIZES = {"sm": " vg-icon--sm", "md": "", "lg": " vg-icon--lg"}


@register.simple_tag
def contact_email() -> str:
    """The site's contact e-mail (E-F4.7); empty until the owner fills it in."""
    return str(settings.CONTACT_EMAIL)


@register.simple_tag
def beta_version() -> str:
    """Version of the legal texts: the beta notice comes back when it changes (D-091)."""
    from apps.core import legal

    return legal.VERSION.isoformat()


_SEAL_IDS = itertools.count(1)
_SEAL_SIZES = {
    "sm": (3.6, 4.4, False),
    "md": (3.2, 4.0, False),
    "lg": (2.6, 3.4, True),
    "xl": (2.4, 3.2, True),
}


@register.simple_tag
def seal(size: str = "sm", label: str = "") -> SafeString:
    """The Verified seal (D-093): a planet with a check, crossed by an orbit. Ids are unique per use,
    so the gradient survives when another copy sits in a hidden part of the page."""
    if size not in _SEAL_SIZES:
        raise template.TemplateSyntaxError(f"bad seal size {size!r}")
    orbit, check, sparkle = _SEAL_SIZES[size]
    n = next(_SEAL_IDS)
    a11y = format_html('role="img" aria-label="{}"', label) if label else SafeString('aria-hidden="true"')
    star = (
        SafeString(
            '<path d="M40.5 2.5l1.4 3.4 3.4 1.4-3.4 1.4-1.4 3.4-1.4-3.4-3.4-1.4 3.4-1.4z" fill="#FFD000"/>'
        )
        if sparkle
        else ""
    )
    ring = 'cx="24" cy="24" rx="22" ry="7.5" fill="none" stroke="#FFD000" stroke-width="{}"'
    return format_html(
        '<svg class="vg-seal vg-seal--{size}" viewBox="0 0 48 48" focusable="false" {a11y}>'
        '<defs><linearGradient id="vg-sg{n}" x1="9" y1="9" x2="39" y2="39" gradientUnits="userSpaceOnUse">'
        '<stop offset="0" stop-color="#7C3AED"/><stop offset="1" stop-color="#0A5CFF"/></linearGradient>'
        '<clipPath id="vg-sf{n}"><rect x="-12" y="24" width="72" height="36"/></clipPath></defs>'
        '<g transform="rotate(-24 24 24)"><ellipse {back}/>'
        '<circle cx="24" cy="24" r="14.5" fill="url(#vg-sg{n})"/>'
        '<ellipse {front} clip-path="url(#vg-sf{n})"/></g>'
        '<path d="M17.4 24.6l4.7 4.7 9.2-10.4" fill="none" stroke="#fff" stroke-width="{check}" '
        'stroke-linecap="round" stroke-linejoin="round"/>{star}</svg>',
        size=size,
        a11y=a11y,
        n=n,
        back=SafeString(ring.format(orbit)),
        front=SafeString(ring.format(orbit)),
        check=check,
        star=star,
    )


@register.simple_tag
def icon(name: str, size: str = "md", label: str = "") -> SafeString:
    """Lucide icon from the sprite. Decorative unless `label` is given (then announced)."""
    if not _NAME.fullmatch(name) or size not in _SIZES:
        raise template.TemplateSyntaxError(f"bad icon {name!r} / size {size!r}")
    href = f"{static('core/icons.svg')}#{name}"
    if label:
        return format_html(
            '<svg class="vg-icon{}" role="img" aria-label="{}"><use href="{}"></use></svg>',
            _SIZES[size],
            label,
            href,
        )
    return format_html(
        '<svg class="vg-icon{}" aria-hidden="true"><use href="{}"></use></svg>', _SIZES[size], href
    )


@register.filter
def initials(text: str) -> str:
    words = [w for w in re.split(r"[\s@._-]+", str(text)) if w]
    return "".join(w[0] for w in words[:2]).upper() or "?"


@register.filter
def hue(text: str) -> int:
    """Stable color class (0-11) per person for avatar initials (COMP-09): vg-avatar--h{{ x|hue }}."""
    return int(hashlib.sha256(str(text).encode()).hexdigest()[:4], 16) % 12


# ---- Domain components (E-F3.4 part 2, design/componentes/catalogo.md COMP-22..32) -----------
# They take plain data (a dict or any object with the same attribute names), so core never
# imports catalog/creators/collections models. Field names are documented per tag.


def _get(obj: Any, key: str, default: Any = None) -> Any:
    if isinstance(obj, Mapping):
        return obj.get(key, default)
    return getattr(obj, key, default)


FORMAT_LABELS = {
    "software": _("App"),
    "file": _("Spreadsheet"),
    "game": _("Game"),
    "book": _("Book"),
}
HEAT_LABELS = {"warm": _("Warm"), "hot": _("Hot"), "boiling": _("Boiling")}
CREATOR_CLASSES = {
    "solo": _("Solo creator"),
    "indie_team": _("Indie team"),
    "startup": _("Startup"),
    "oss_community": _("Open source community"),
    "established": _("Established company"),
    "pending": _("Not classified yet"),
}


@register.filter
def format_label(fmt: str) -> str:
    return str(FORMAT_LABELS.get(fmt, fmt))


@register.filter
def creator_class(kind: str) -> str:
    return str(CREATOR_CLASSES.get(kind, kind))


@register.simple_tag
def cover(item: Any, plain: bool = False) -> SafeString:
    """COMP-32. `item`: name, format, cover_url (optional). The image is decorative: the name
    is always in the text next to it."""
    url = _get(item, "cover_url")
    if url:
        return format_html('<img src="{}" alt="" loading="lazy" decoding="async">', url)
    return cover_svg(str(_get(item, "name", "")), str(_get(item, "format", "software")), with_name=not plain)


@register.inclusion_tag("ui/components/heat.html")
def heat(data: Any) -> dict[str, Any]:
    """COMP-23. `data`: value (0-100), level (warm | hot | boiling). Nothing when there is no data."""
    level = _get(data, "level") if data else None
    return {"value": _get(data, "value") if data else None, "label": HEAT_LABELS.get(level or "")}


@register.inclusion_tag("ui/components/product_card.html")
def product_card(item: Any) -> dict[str, Any]:
    """COMP-22. `item`: url, name, tagline, format, author, price, heat, sponsored, cover_url, verified."""
    return {"item": item}


@register.inclusion_tag("ui/components/feature_card.html")
def feature_card(item: Any, eyebrow: str = "") -> dict[str, Any]:
    """COMP-22, wide highlight. Same fields as product_card."""
    return {"item": item, "eyebrow": eyebrow}


@register.inclusion_tag("ui/components/collection_card.html")
def collection_card(collection: Any) -> dict[str, Any]:
    """COMP-24. `collection`: url, name, by, team (bool), count, followers, items (covers, 1-3)."""
    return {"c": collection, "works": list(_get(collection, "items", []))[:3]}


@register.inclusion_tag("ui/components/playlist_row.html")
def playlist_row(position: int, item: Any, note: str = "") -> dict[str, Any]:
    """COMP-24, numbered row of an open collection. `note` is "why it is here"."""
    return {"position": position, "item": item, "note": note}


@register.inclusion_tag("ui/components/recommendation.html")
def recommendation(post: Any) -> dict[str, Any]:
    """COMP-25. `post`: who, collection, quote, item, likes, item_url."""
    return {"post": post}


@register.inclusion_tag("ui/components/creator_card.html")
def creator_card(creator: Any, minis: bool = False) -> dict[str, Any]:
    """COMP-26. `creator`: url, name, photo (optional), classification, summary, works (1-3 items).
    Works first; with `minis`, the person first and the works as 3 small squares (Creators tab, D-090),
    plus `formats` and `count` when given."""
    formats = [str(FORMAT_LABELS.get(f, f)) for f in _get(creator, "formats", [])][:2]
    return {"cr": creator, "works": list(_get(creator, "works", []))[:3], "minis": minis, "formats": formats}


@register.inclusion_tag("ui/components/modality.html")
def modality(
    official: bool,
    claim_url: str = "",
    fix_url: str = "",
    remove_url: str = "",
    verified: bool = False,
    team: bool = False,
) -> dict[str, Any]:
    """COMP-27. Right under the breadcrumb on the item page. "Link proven" only with the badge (D-093)."""
    return {
        "official": official,
        "claim_url": claim_url,
        "fix_url": fix_url,
        "remove_url": remove_url,
        "verified": verified,
        "team": team,
    }


TRUST_FIELDS = [
    ("published_by", "user", _("Who published")),
    ("leads_to", "link", _("Leads to")),
    ("price", "tag", _("Price")),
    ("works_on", "monitor-smartphone", _("Works on")),
    ("macros", "file-code", _("Contains macros or scripts")),
    ("updated", "refresh-cw", _("Last update")),
]


@register.inclusion_tag("ui/components/trust_sheet.html")
def trust_sheet(trust: Any) -> dict[str, Any]:
    """COMP-28. Always the same 6 fields in the same order; a missing one says "Not provided".
    `trust`: published_by, leads_to, price, works_on, macros, updated; each a dict
    {value, note} or a plain string."""
    rows = []
    for key, icon_name, label in TRUST_FIELDS:
        entry = _get(trust, key)
        value, note = (
            (_get(entry, "value"), _get(entry, "note")) if isinstance(entry, Mapping) else (entry, None)
        )
        rows.append({"icon": icon_name, "label": label, "value": value, "note": note})
    return {"rows": rows}


@register.inclusion_tag("ui/components/item_stats.html")
def item_stats(stats: Any) -> dict[str, Any]:
    """COMP-29. Up to 5 separate indicators (3 on phones), never summed into one score.
    `stats`: list of {label, value, note, heat (bool)}."""
    return {"stats": list(stats)[:5]}


@register.inclusion_tag("ui/components/timeline.html")
def timeline(events: Any) -> dict[str, Any]:
    """COMP-30. `events`: list of {icon, title, detail, when, private (only you see it)}."""
    return {"events": events}


@register.inclusion_tag("ui/components/queue_item.html")
def queue_item(entry: Any) -> dict[str, Any]:
    """COMP-31. `entry`: url, kind, title, sender, age, checks (list of {label, ok}), priority
    (low | medium | high)."""
    return {"q": entry}


@register.inclusion_tag("ui/components/share.html", takes_context=True)
def share_button(context: Any, title: str, size: str = "sm") -> dict[str, Any]:
    """Share (D-095): the phone's own share sheet; on a computer, copy the link, WhatsApp or e-mail.
    The address is this page's, without the query string."""
    request = context["request"]
    url = request.build_absolute_uri(request.path)
    return {"url": url, "title": title, "message": f"{title} {url}", "size": size}
