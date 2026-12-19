"""scripts/i18n.py: pseudo-locale and the CI gate for missing translations."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType

import pytest
from babel.messages.catalog import Catalog

ROOT = Path(__file__).resolve().parent.parent


def _load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("vg_i18n", ROOT / "scripts" / "i18n.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


i18n = _load()


@pytest.mark.parametrize(
    "text",
    ["Hello", "Hi %(name)s, you have %(count)d items", "50%% off", 'Go <a href="/x">here</a> &amp; {slot}'],
)
def test_pseudo_keeps_placeholders_and_grows(text: str) -> None:
    result = i18n.pseudo(text)
    for token in i18n._PROTECTED.findall(text):
        assert token in result
    assert len(result) >= len(text) * 1.3
    assert result.startswith("[")
    assert result.endswith("]")


def _template(*ids: str) -> Catalog:
    template = Catalog(domain="django")
    for msgid in ids:
        template.add(msgid)
    return template


def _write_catalogs(locale_dir: Path, translations: dict[str, str]) -> None:
    for locale in i18n.TARGET_LOCALES:
        catalog = Catalog(locale=locale, domain="django")
        for msgid, string in translations.items():
            catalog.add(msgid, string)
        i18n._write(i18n.po_path(locale, locale_dir), catalog)


def test_complete_catalogs_pass(tmp_path: Path) -> None:
    _write_catalogs(tmp_path, {"Hello": "Olá"})
    assert i18n.check_catalogs(_template("Hello"), tmp_path) == []


def test_missing_translation_fails(tmp_path: Path) -> None:
    _write_catalogs(tmp_path, {"Hello": ""})
    problems = i18n.check_catalogs(_template("Hello"), tmp_path)
    assert any("missing translation: 'Hello'" in problem for problem in problems)


def test_new_message_not_extracted_fails(tmp_path: Path) -> None:
    _write_catalogs(tmp_path, {"Hello": "Olá"})
    problems = i18n.check_catalogs(_template("Hello", "Goodbye"), tmp_path)
    assert any("out of date" in problem for problem in problems)


def test_broken_placeholder_fails(tmp_path: Path) -> None:
    _write_catalogs(tmp_path, {"Hi %(name)s": "Oi %(nome)s"})
    problems = i18n.check_catalogs(_template("Hi %(name)s"), tmp_path)
    assert problems


def test_missing_catalog_fails(tmp_path: Path) -> None:
    assert any("missing catalog" in problem for problem in i18n.check_catalogs(_template("Hello"), tmp_path))
