"""Module boundaries must be enforced by the real import-linter contracts (E-F3.1 acceptance)."""

from __future__ import annotations

import os
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def _fake_project(tmp_path: Path, violation: bool) -> Path:
    """Copy the real contracts into a throwaway project made of empty app packages."""
    config = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    contracts = config["tool"]["importlinter"]["contracts"]
    apps = sorted(p.name for p in (ROOT / "apps").iterdir() if (p / "__init__.py").exists())
    (tmp_path / "apps").mkdir()
    (tmp_path / "apps" / "__init__.py").write_text("", encoding="utf-8")
    for app in apps:
        (tmp_path / "apps" / app).mkdir()
        (tmp_path / "apps" / app / "__init__.py").write_text("", encoding="utf-8")
    if violation:
        # identity -> creators is the cycle found in the schema review (C2).
        (tmp_path / "apps" / "identity" / "signup.py").write_text("import apps.creators\n", encoding="utf-8")
    lines = ["[importlinter]", "root_package = apps", ""]
    for i, contract in enumerate(contracts):
        lines += [f"[importlinter:contract:c{i}]", f"name = {contract['name']}", f"type = {contract['type']}"]
        lines += ["source_modules =", *(f"    {m}" for m in contract["source_modules"])]
        lines += ["forbidden_modules =", *(f"    {m}" for m in contract["forbidden_modules"]), ""]
    cfg = tmp_path / ".importlinter"
    cfg.write_text("\n".join(lines), encoding="utf-8")
    return cfg


def _lint(tmp_path: Path, cfg: Path) -> subprocess.CompletedProcess[str]:
    exe = Path(sys.executable).with_name("lint-imports.exe" if os.name == "nt" else "lint-imports")
    env = {**os.environ, "PYTHONPATH": str(tmp_path)}
    return subprocess.run(
        [str(exe), "--config", str(cfg), "--no-cache"],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def test_clean_project_passes(tmp_path: Path) -> None:
    result = _lint(tmp_path, _fake_project(tmp_path, violation=False))
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize("violation", [True])
def test_forbidden_import_is_detected(tmp_path: Path, violation: bool) -> None:
    result = _lint(tmp_path, _fake_project(tmp_path, violation=violation))
    assert result.returncode != 0
    assert "apps.identity.signup -> apps.creators" in result.stdout
