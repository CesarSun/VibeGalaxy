"""Every icon a template or component asks for must be in the generated sprite (scripts/tools.py)."""

from __future__ import annotations

import re
from pathlib import Path

from apps.core.templatetags.ui import TRUST_FIELDS
from scripts.tools import ICONS, STATIC

ROOT = Path(__file__).resolve().parent.parent
LITERAL = re.compile(r"""\{%\s*icon\s+["']([a-z0-9-]+)["']""")


def test_icons_used_by_templates_are_in_the_sprite() -> None:
    used = {
        name
        for path in (ROOT / "apps").rglob("*.html")
        for name in LITERAL.findall(path.read_text(encoding="utf-8"))
    }
    used |= {icon for _, icon, _ in TRUST_FIELDS}
    sprite = set(re.findall(r'<symbol id="([a-z0-9-]+)"', (STATIC / "icons.svg").read_text(encoding="utf-8")))
    assert used - set(ICONS) == set(), "add these to ICONS in scripts/tools.py, then run: tools.py icons"
    assert set(ICONS) <= sprite, "icons.svg is out of date: run python scripts/tools.py icons"
