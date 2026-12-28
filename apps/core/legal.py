"""Legal pages of the beta (E-F4.7, D-091): terms, privacy, publishing rules, copyright.

The texts live in `legal_texts/<language>/<document>.md`, in a tiny format anyone can edit:
`# Title`, `> summary line`, `## Section`, paragraphs separated by a blank line, `- list item`.
`{operator}`, `{email}` and `{version}` are filled in from the settings.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from functools import cache
from pathlib import Path

from django.conf import settings
from django.utils.formats import date_format

FOLDER = Path(__file__).with_name("legal_texts")
DOCUMENTS = ("terms", "privacy", "rules", "copyright", "about")
VERSIONED = ("terms", "privacy", "rules", "copyright")  # "about" is a plain page, no version
# Bump on a change people must accept again (terms or privacy); kept on the account (D-091).
VERSION = date(2026, 12, 23)
CHANGES = {
    "pt-br": "Privacidade: entram as mensagens e conversas do “Falar com quem fez”.",
    "en": "Privacy: “Talk to the maker” messages and conversations added.",
    "es": "Privacidad: se añaden los mensajes y conversaciones de “Hablar con quien lo hizo”.",
}
PENDING = {"pt-br": "(a preencher)", "en": "(to be filled in)", "es": "(por completar)"}


@dataclass
class Section:
    anchor: str
    title: str
    blocks: list[tuple[str, list[str]]] = field(default_factory=list)  # ("p", [text]) or ("ul", items)


@dataclass
class Document:
    key: str
    title: str
    summary: list[str]
    sections: list[Section]
    version: date
    changes: str


def _language(language: str) -> str:
    code = language.lower()
    return code if (FOLDER / code).is_dir() else "en"


def _fill(text: str, language: str) -> str:
    pending = PENDING.get(language, PENDING["en"])
    return (
        text.replace("{operator}", settings.OPERATOR_NAME or pending)
        .replace("{email}", settings.CONTACT_EMAIL or pending)
        .replace("{version}", date_format(VERSION, "SHORT_DATE_FORMAT"))
    )


@cache
def _raw(language: str, key: str) -> str:
    return (FOLDER / language / f"{key}.md").read_text(encoding="utf-8")


def read(key: str, language: str) -> Document:
    if key not in DOCUMENTS:
        raise KeyError(key)
    code = _language(language)
    title = ""
    summary: list[str] = []
    sections: list[Section] = []
    paragraph: list[str] = []
    items: list[str] = []

    def flush() -> None:
        if not sections:
            paragraph.clear()
            items.clear()
            return
        if paragraph:
            sections[-1].blocks.append(("p", [" ".join(paragraph)]))
            paragraph.clear()
        if items:
            sections[-1].blocks.append(("ul", list(items)))
            items.clear()

    for line in _fill(_raw(code, key), code).splitlines():
        text = line.strip()
        if text.startswith("## "):
            flush()
            sections.append(Section(f"s{len(sections) + 1}", text[3:].strip()))
        elif text.startswith("# "):
            title = text[2:].strip()
        elif text.startswith("> "):
            summary.append(text[2:].strip())
        elif text.startswith("- "):
            if paragraph:
                flush()
            items.append(text[2:].strip())
        elif not text:
            flush()
        else:
            if items:
                flush()
            paragraph.append(text)
    flush()
    return Document(key, title, summary, sections, VERSION, CHANGES.get(code, CHANGES["en"]))
