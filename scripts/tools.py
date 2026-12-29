"""Front-end tools with pinned versions and hashes (D-076). No npm.

Usage:
  python scripts/tools.py fetch     download Tailwind, Lucide and axe-core into .tools/ (hash-checked)
  python scripts/tools.py icons     write apps/core/static/core/icons.svg from the icons in ICONS
  python scripts/tools.py css       build apps/core/static/core/app.css with Tailwind
  python scripts/tools.py check     fail if icons.svg or app.css are out of date (CI gate)

The Inter font files are committed (apps/core/static/core/fonts, SIL OFL); their source zip is
pinned below for reference. The test browser is installed by Playwright (see README).
"""

from __future__ import annotations

import base64
import hashlib
import platform
import re
import subprocess
import sys
import tarfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / ".tools"
STATIC = ROOT / "apps" / "core" / "static" / "core"

TAILWIND_VERSION = "4.3.5"
TAILWIND_SHA256 = {
    # From the release's sha256sums.txt
    "windows-x64.exe": "2803583268c53f4713e89943e211081fddb186c0a4a7d07b5c342c6ae853ec95",
    "linux-x64": "e47695cee3f0d90623a91f3939b08bdee610eb5ad99340adff9d4145b284d6cc",
    "macos-arm64": "f3f4f5d1727e2b693b8f1c9a1492b5dd87008c86ea286bee1589cb458e6235fc",
}
LUCIDE = (
    "https://registry.npmjs.org/lucide-static/-/lucide-static-1.87.0.tgz",
    "sha512-PqBn/aXv1MQLE18HqRO9iBzaH7nehke0Yu9B1Js/PFv0penav2j7LcyHr7lf30ssB1cNjW13OkuYmFfOwYGj+g==",
)
AXE = (
    "https://registry.npmjs.org/axe-core/-/axe-core-4.14.1.tgz",
    "sha512-FHfa+lmNjQZfJz1q8wKqIDwC6DExcHt/pkjNQb09a3NPjCKg2rhu5qb2S4r76ASyFNNtuFooJpZe37OgudVGtQ==",
)
INTER_ZIP = (
    "https://github.com/rsms/inter/releases/download/v4.1/Inter-4.1.zip",
    "sha256:9883fdd4a49d4fb66bd8177ba6625ef9a64aa45899767dde3d36aa425756b11e",
)

# Lucide icons used by the templates (ISC license). Add a name here, then run `icons`.
ICONS = [
    # top of Explore and sharing (D-095)
    "undo-2",
    "pause",
    "play",
    "share-2",
    # domain components (E-F3.4 part 2)
    "pencil",
    "thumbs-up",
    "shopping-bag",
    "clock",
    "flame",
    "monitor-smartphone",
    "file-code",
    "refresh-cw",
    "tag",
    "link",
    "shield-check",
    "arrow-up-right",
    "bell",
    "check",
    "chevron-down",
    "chevron-left",
    "chevron-right",
    "circle-alert",
    "circle-check",
    "compass",
    "copy",
    "download",
    "external-link",
    "eye-off",
    "globe",
    "languages",
    "flag",
    "heart",
    "info",
    "layers",
    "loader-circle",
    "lock",
    "log-out",
    "mail",
    "menu",
    "moon",
    "plus",
    "search",
    "settings",
    "shield",
    "sun",
    "trash-2",
    "triangle-alert",
    "user",
    "users",
    "x",
    "ellipsis",
    "message-circle",
]


def _tailwind_asset() -> str:
    system, machine = platform.system().lower(), platform.machine().lower()
    arch = "arm64" if machine in {"arm64", "aarch64"} else "x64"
    if system == "windows":
        return f"windows-{arch}.exe"
    return f"{'macos' if system == 'darwin' else 'linux'}-{arch}"


def tailwind_path() -> Path:
    return TOOLS / f"tailwindcss-{_tailwind_asset()}"


def _download(url: str, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=600) as response, target.open("wb") as handle:  # noqa: S310
        while chunk := response.read(1 << 20):
            handle.write(chunk)


def _verify(path: Path, expected: str) -> None:
    algorithm, _, value = (
        expected.partition("-") if expected.startswith("sha512-") else expected.partition(":")
    )
    digest = hashlib.new(algorithm, path.read_bytes()).digest()
    actual = base64.b64encode(digest).decode() if expected.startswith("sha512-") else digest.hex()
    if actual != value:
        path.unlink()
        raise SystemExit(f"hash mismatch for {path.name}: refusing to use it")


def fetch() -> None:
    asset = _tailwind_asset()
    binary = tailwind_path()
    if asset not in TAILWIND_SHA256:
        raise SystemExit(f"no pinned Tailwind hash for {asset}; add it from the release's sha256sums.txt")
    if not binary.is_file():
        url = f"https://github.com/tailwindlabs/tailwindcss/releases/download/v{TAILWIND_VERSION}/tailwindcss-{asset}"
        _download(url, binary)
    _verify(binary, f"sha256:{TAILWIND_SHA256[asset]}")
    binary.chmod(0o755)
    for url, integrity in (LUCIDE, AXE):
        archive = TOOLS / url.rsplit("/", 1)[1]
        if not archive.is_file():
            _download(url, archive)
        _verify(archive, integrity)
        folder = TOOLS / archive.name.removesuffix(".tgz")
        if not folder.is_dir():
            with tarfile.open(archive) as tar:
                tar.extractall(folder, filter="data")
    print("tools ok")


def _lucide_dir() -> Path:
    return TOOLS / LUCIDE[0].rsplit("/", 1)[1].removesuffix(".tgz") / "package" / "icons"


def axe_script() -> Path:
    return TOOLS / AXE[0].rsplit("/", 1)[1].removesuffix(".tgz") / "package" / "axe.min.js"


def build_icons() -> str:
    symbols = []
    for name in sorted(ICONS):
        svg = (_lucide_dir() / f"{name}.svg").read_text(encoding="utf-8")
        body = re.sub(r"(?s)^.*?<svg[^>]*>|</svg>\s*$|<!--.*?-->", "", svg)
        body = re.sub(r"\s*\n\s*", "", body)
        symbols.append(f'<symbol id="{name}" viewBox="0 0 24 24">{body}</symbol>')
    return (
        "<!-- Lucide icons (ISC license, https://lucide.dev), generated by scripts/tools.py -->\n"
        '<svg xmlns="http://www.w3.org/2000/svg">\n' + "\n".join(symbols) + "\n</svg>\n"
    )


def build_css(output: Path) -> None:
    subprocess.run(
        [str(tailwind_path()), "-i", "assets/css/app.css", "-o", str(output), "--minify"],
        cwd=ROOT,
        check=True,
        capture_output=True,
    )


def main(argv: list[str]) -> int:
    command = argv[1] if len(argv) > 1 else ""
    if command == "fetch":
        fetch()
    elif command == "icons":
        (STATIC / "icons.svg").write_text(build_icons(), encoding="utf-8", newline="\n")
        print("wrote icons.svg")
    elif command == "css":
        build_css(STATIC / "app.css")
        print("wrote app.css")
    elif command == "check":
        problems = []
        if (STATIC / "icons.svg").read_text(encoding="utf-8") != build_icons():
            problems.append("icons.svg out of date: run python scripts/tools.py icons")
        fresh = TOOLS / "app.check.css"
        build_css(fresh)
        if fresh.read_bytes() != (STATIC / "app.css").read_bytes():
            problems.append("app.css out of date: run python scripts/tools.py css")
        for problem in problems:
            print(problem)
        if problems:
            return 1
        print("front-end assets up to date")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
