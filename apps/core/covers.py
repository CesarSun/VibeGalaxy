"""Generated covers (COMP-32): used when a creation has no authorised image.

Port of `genCover` from design/referencias/E-F2.5-design-system.html (approved, D-055).
Deep gradient picked from the name (same name, same cover), a drawing of the format and the
name in white Inter. Never uses third-party logos. Server-rendered SVG, no script, no style
attribute, so it works under a strict Content-Security-Policy.
"""

from __future__ import annotations

from html import escape

from django.utils.safestring import SafeString, mark_safe

# (dark, light) pairs: white text on the dark end keeps contrast >= 6.3:1 (catalogue rule).
PALETTE = [
    ("#0B1E4A", "#2F6BFF"),
    ("#3A0A1E", "#FF3B5C"),
    ("#06301F", "#12C27A"),
    ("#3A2600", "#FFB800"),
    ("#1E0B45", "#8B5CFF"),
    ("#062B33", "#14B8D4"),
]
FORMATS = ("software", "file", "game", "book")
MAX_NAME = 28  # characters that fit the 280 px text line at 17 px


def name_hash(name: str) -> int:
    """Same arithmetic as the JavaScript prototype (32-bit unsigned, UTF-16 code units)."""
    data = name.encode("utf-16-le")
    value = 0
    for i in range(0, len(data), 2):
        value = (value * 31 + (data[i] | data[i + 1] << 8)) & 0xFFFFFFFF
    return value


def _mix(a: str, b: str, t: float) -> str:
    pa = [int(a[i : i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i : i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(pa, pb, strict=True))


def _initials(name: str) -> str:
    return "".join(word[0] for word in name.split()[:2]).upper()


def _drawing(fmt: str, light: str, h: int, initials: str) -> str:
    if fmt == "software":
        return (
            f'<rect x="112" y="40" width="96" height="96" rx="26" fill="{light}"/>'
            '<rect x="112" y="40" width="96" height="48" rx="26" fill="#fff" opacity=".18"/>'
            '<text x="160" y="104" text-anchor="middle" font-size="40" font-weight="700" fill="#fff" '
            f'font-family="Inter,sans-serif">{escape(initials)}</text>'
        )
    if fmt == "file":
        cells = []
        for r in range(6):
            for c in range(5):
                fill, opacity = (light, 1.0) if r == 0 else ("#fff", 0.12 + ((r * c + h) % 4) * 0.06)
                cells.append(
                    f'<rect x="{60 + c * 42}" y="{34 + r * 20}" width="38" height="16" rx="3" '
                    f'fill="{fill}" opacity="{opacity:.2f}"/>'
                )
        return "".join(cells)
    if fmt == "game":
        tiles = []
        for i in range(40):
            lit = (i * 7 + h) % 5 == 0
            tiles.append(
                f'<rect x="{40 + (i % 10) * 24}" y="{40 + (i // 10) * 24}" width="20" height="20" rx="3" '
                f'fill="{light if lit else "#fff"}" opacity="{1 if lit else 0.1}"/>'
            )
        return "".join(tiles)
    return (  # book
        f'<rect x="118" y="22" width="84" height="120" rx="4" fill="{light}"/>'
        '<rect x="118" y="22" width="10" height="120" fill="#000" opacity=".25"/>'
        '<rect x="138" y="44" width="52" height="7" rx="3.5" fill="#fff" opacity=".9"/>'
        '<rect x="138" y="58" width="36" height="5" rx="2.5" fill="#fff" opacity=".6"/>'
    )


def cover_svg(name: str, fmt: str, *, with_name: bool = True) -> SafeString:
    """Decorative SVG (aria-hidden): the name is always also in the page text.
    `with_name=False` for small crops (mosaics), where the name would be cut."""
    name = " ".join(name.split()) or "?"
    fmt = fmt if fmt in FORMATS else "software"
    h = name_hash(name)
    dark, light = PALETTE[h % len(PALETTE)]
    gid = f"vgc{h:08x}{FORMATS.index(fmt)}"
    label = name if len(name) <= MAX_NAME else name[: MAX_NAME - 1].rstrip() + "…"
    svg = (
        '<svg viewBox="0 0 320 200" preserveAspectRatio="xMidYMid slice" '
        'aria-hidden="true" focusable="false">'
        f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{dark}"/><stop offset="1" stop-color="{_mix(dark, light, 0.35)}"/>'
        f'</linearGradient></defs><rect width="320" height="200" fill="url(#{gid})"/>'
        f"{_drawing(fmt, light, h, _initials(name))}"
    )
    if with_name:
        svg += (
            '<text x="20" y="182" font-size="17" font-weight="600" fill="#fff" '
            f'font-family="Inter,sans-serif">{escape(label)}</text>'
        )
    svg += "</svg>"
    return mark_safe(svg)  # noqa: S308 - every interpolated text is escaped above
