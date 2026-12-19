"""Fail if a likely secret is about to be versioned (docs/06-seguranca.md §3, Fundação).

Scans files tracked by git plus untracked files that are not ignored. No dependencies.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

PATTERNS: dict[str, re.Pattern[str]] = {
    "private key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    "AWS access key": re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    "GitHub token": re.compile(
        r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b|\bgithub_pat_[A-Za-z0-9_]{40,}\b"
    ),
    "Slack token": re.compile(r"\bxox[abpors]-[A-Za-z0-9-]{10,}\b"),
    "API secret key": re.compile(r"\bsk-(?:live|proj|ant)?[-_]?[A-Za-z0-9]{24,}\b"),
    "Google API key": re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b"),
    "assigned secret": re.compile(
        r"""(?i)\b(?:secret|password|passwd|token|api_key)\w*\s*[:=]\s*["'][^"'\s]{16,}["']"""
    ),
}
# Known fake values. Test fixtures mark obviously fake secrets with "not-a-secret".
ALLOWED_VALUES = {"insecure-local-only-key-do-not-use-in-production", "not-a-secret"}
SKIP_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".woff", ".woff2", ".pdf", ".sqlite3"}
FORBIDDEN_FILES = re.compile(r"(^|/)(\.env(\..+)?|.*\.(pem|key|p12))$")


def candidate_files(root: Path) -> list[Path]:
    out = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=root,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return [root / line for line in out.splitlines() if line]


def scan(root: Path) -> list[str]:
    problems: list[str] = []
    for path in candidate_files(root):
        rel = path.relative_to(root).as_posix()
        if FORBIDDEN_FILES.search(rel) and not rel.endswith(".env.example"):
            problems.append(f"{rel}: file type must never be versioned")
            continue
        if path.suffix.lower() in SKIP_SUFFIXES or not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            for label, pattern in PATTERNS.items():
                match = pattern.search(line)
                if match and not any(v in match.group(0) for v in ALLOWED_VALUES):
                    problems.append(f"{rel}:{lineno}: possible {label}")
    return problems


def main() -> int:
    problems = scan(Path(__file__).resolve().parent.parent)
    for problem in problems:
        print(problem)
    print(f"secret scan: {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
