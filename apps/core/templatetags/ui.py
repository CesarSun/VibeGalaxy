"""Design system helpers for templates (E-F3.4)."""

from __future__ import annotations

import hashlib
import re

from django import template
from django.templatetags.static import static
from django.utils.html import format_html
from django.utils.safestring import SafeString

register = template.Library()
_NAME = re.compile(r"[a-z0-9-]+")
_SIZES = {"sm": " vg-icon--sm", "md": "", "lg": " vg-icon--lg"}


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
