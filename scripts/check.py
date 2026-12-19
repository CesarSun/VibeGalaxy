"""Run every local quality gate, in CI order (docs/08-operacao.md §4). Usage: python scripts/check.py"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIN = Path(sys.executable).parent

STEPS: list[tuple[str, list[str]]] = [
    ("format", [str(BIN / "ruff"), "format", "--check", "."]),
    ("lint", [str(BIN / "ruff"), "check", "."]),
    ("types", [str(BIN / "mypy"), "apps", "config", "scripts", "tests", "manage.py"]),
    ("boundaries", [str(BIN / "lint-imports")]),
    ("secrets", [sys.executable, "scripts/check_secrets.py"]),
    ("translations", [sys.executable, "scripts/i18n.py", "check"]),
    ("design tokens", [sys.executable, "scripts/build_tokens.py", "--check"]),
    ("front-end assets", [sys.executable, "scripts/tools.py", "check"]),
    ("django check", [sys.executable, "manage.py", "check", "--fail-level", "WARNING"]),
    ("migrations", [sys.executable, "manage.py", "makemigrations", "--check", "--dry-run"]),
    ("tests", [str(BIN / "pytest")]),
]


def main() -> int:
    failed = []
    for name, cmd in STEPS:
        print(f"== {name}", flush=True)
        if subprocess.run(cmd, cwd=ROOT, check=False).returncode != 0:
            failed.append(name)
    print("FAILED: " + ", ".join(failed) if failed else "ALL CHECKS PASSED")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
