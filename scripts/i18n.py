"""Translation catalogs with Babel, no GNU gettext needed (docs/04-arquitetura.md §7).

Usage: python scripts/i18n.py extract | check | compile

- extract: collect messages from apps/**/*.py and templates, update locale/<lang>/LC_MESSAGES/django.po
- check:   fail if any catalog is stale, untranslated, fuzzy or has broken placeholders (CI gate)
- compile: write .mo files (git-ignored), plus the pseudo-locale en_XA for layout testing

English is the source language (msgids), so only pt_BR and es have catalogs.
"""

from __future__ import annotations

import io
import os
import re
import sys
from collections.abc import Iterable, Iterator
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django  # noqa: E402
from babel.messages.catalog import Catalog  # noqa: E402
from babel.messages.extract import extract  # noqa: E402
from babel.messages.mofile import write_mo  # noqa: E402
from babel.messages.pofile import read_po, write_po  # noqa: E402

LOCALE_DIR = ROOT / "locale"
SOURCE_DIRS = [ROOT / "apps", ROOT / "templates"]
TARGET_LOCALES = ["pt_BR", "es"]
PSEUDO_LOCALE = "en_XA"
DOMAIN = "django"

# Django's translation functions, in Babel keyword-spec form.
PY_KEYWORDS = {
    "_": None,
    "gettext": None,
    "gettext_lazy": None,
    "gettext_noop": None,
    "ngettext": (1, 2),
    "ngettext_lazy": (1, 2),
    "pgettext": ((1, "c"), 2),
    "pgettext_lazy": ((1, "c"), 2),
    "npgettext": ((1, "c"), 2, 3),
    "npgettext_lazy": ((1, "c"), 2, 3),
}
COMMENT_TAGS = ["Translators"]

Key = tuple[str, str | None]  # (msgid, context)


def _sources() -> Iterator[Path]:
    for base in SOURCE_DIRS:
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*")):
            parts = set(path.parts)
            if "migrations" in parts or "tests" in parts or "__pycache__" in parts:
                continue
            if path.suffix == ".py" or (path.suffix in {".html", ".txt"} and "templates" in parts):
                yield path


def build_template() -> Catalog:
    """Catalog of every message currently in the source code."""
    from django.utils.translation.template import templatize

    template = Catalog(domain=DOMAIN, project="VibeGalaxy", fuzzy=False)
    for path in _sources():
        source = path.read_text(encoding="utf-8")
        if path.suffix != ".py":
            source = templatize(source, origin=str(path))
        relative = path.relative_to(ROOT).as_posix()
        stream = io.BytesIO(source.encode("utf-8"))
        for lineno, message, comments, context in extract(
            "python", stream, keywords=PY_KEYWORDS, comment_tags=COMMENT_TAGS, strip_comment_tags=True
        ):
            template.add(message, None, [(relative, lineno)], auto_comments=comments, context=context)
    return template


def po_path(locale: str, locale_dir: Path = LOCALE_DIR) -> Path:
    return locale_dir / locale / "LC_MESSAGES" / f"{DOMAIN}.po"


def _read(path: Path, locale: str) -> Catalog:
    with path.open("rb") as handle:
        return read_po(handle, locale=locale, domain=DOMAIN)


def _write(path: Path, catalog: Catalog) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    buffer = io.BytesIO()
    write_po(buffer, catalog, width=100, include_lineno=False, sort_output=True, ignore_obsolete=True)
    data = buffer.getvalue().replace(b"\r\n", b"\n")
    if not path.is_file() or path.read_bytes() != data:
        path.write_bytes(data)


def extract_catalogs(template: Catalog, locale_dir: Path = LOCALE_DIR) -> None:
    for locale in TARGET_LOCALES:
        path = po_path(locale, locale_dir)
        if path.is_file():
            catalog = _read(path, locale)
            catalog.update(template, no_fuzzy_matching=True, update_creation_date=False)
        else:
            catalog = Catalog(locale=locale, domain=DOMAIN, project="VibeGalaxy", fuzzy=False)
            catalog.update(template, no_fuzzy_matching=True)
        _write(path, catalog)
        print(f"updated {path.relative_to(locale_dir.parent).as_posix()}")


def _keys(messages: Iterable[object]) -> set[Key]:
    keys: set[Key] = set()
    for message in messages:
        msgid = getattr(message, "id", "")
        if msgid:
            keys.add(
                (msgid[0] if isinstance(msgid, tuple | list) else msgid, getattr(message, "context", None))
            )
    return keys


def check_catalogs(template: Catalog, locale_dir: Path = LOCALE_DIR) -> list[str]:
    """Problems that must block CI. Empty list means every catalog is complete."""
    problems: list[str] = []
    expected = _keys(template)
    for locale in TARGET_LOCALES:
        path = po_path(locale, locale_dir)
        if not path.is_file():
            problems.append(f"{locale}: missing catalog (run: python scripts/i18n.py extract)")
            continue
        catalog = _read(path, locale)
        present = _keys(catalog)
        if present != expected:
            problems.append(
                f"{locale}: catalog out of date, {len(expected - present)} new / {len(present - expected)} "
                "removed messages (run: python scripts/i18n.py extract)"
            )
        for message in catalog:
            if not message.id:
                continue
            label = message.id[0] if isinstance(message.id, tuple | list) else message.id
            strings = message.string if isinstance(message.string, tuple | list) else [message.string]
            if message.fuzzy:
                problems.append(f"{locale}: fuzzy translation: {label!r}")
            elif not all(strings):
                problems.append(f"{locale}: missing translation: {label!r}")
        for message, errors in catalog.check():
            for error in errors:
                problems.append(f"{locale}: {message.id!r}: {error}")
    return problems


# Placeholders, HTML tags and entities pass through the pseudo-locale untouched.
_PROTECTED = re.compile(r"%\([^)]+\)[sdifr]|%[sdifr%]|\{[^{}]*\}|<[^>]+>|&[A-Za-z0-9#]+;")
_ACCENTS = str.maketrans(
    dict(
        zip(
            "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ",
            "àƀçðéƒĝĥîĵķļɱñöþǫŕšţûṽŵẋýžÀßÇÐÉƑĜĤÎĴĶĻṀÑÖÞǪŔŠŢÛṼŴẊÝŽ",
            strict=True,
        )
    )
)
PSEUDO_GROWTH = 0.35


def pseudo(text: str) -> str:
    """Accented, ~35% longer, bracketed text; placeholders and markup preserved."""
    parts: list[str] = []
    last = 0
    for match in _PROTECTED.finditer(text):
        parts.append(text[last : match.start()].translate(_ACCENTS))
        parts.append(match.group())
        last = match.end()
    parts.append(text[last:].translate(_ACCENTS))
    padding = "~" * max(1, round(len(text) * PSEUDO_GROWTH))
    return f"[{''.join(parts)} {padding}]"


def _write_mo(path: Path, catalog: Catalog) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as handle:
        write_mo(handle, catalog, use_fuzzy=False)


def compile_catalogs(template: Catalog, locale_dir: Path = LOCALE_DIR) -> None:
    for locale in TARGET_LOCALES:
        path = po_path(locale, locale_dir)
        if path.is_file():
            _write_mo(path.with_suffix(".mo"), _read(path, locale))
    pseudo_catalog = Catalog(locale="en", domain=DOMAIN, fuzzy=False)
    for message in template:
        if not message.id:
            continue
        if isinstance(message.id, tuple | list):
            string: str | tuple[str, ...] = tuple(pseudo(form) for form in message.id)
        else:
            string = pseudo(message.id)
        pseudo_catalog.add(message.id, string, context=message.context)
    _write_mo(po_path(PSEUDO_LOCALE, locale_dir).with_suffix(".mo"), pseudo_catalog)


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[1] not in {"extract", "check", "compile"}:
        print(__doc__)
        return 2
    django.setup()
    template = build_template()
    if argv[1] == "extract":
        extract_catalogs(template)
    elif argv[1] == "compile":
        compile_catalogs(template)
    else:
        problems = check_catalogs(template)
        for problem in problems:
            print(f"i18n: {problem}")
        if problems:
            return 1
        print(f"i18n: {len(template)} messages translated in {', '.join(TARGET_LOCALES)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
