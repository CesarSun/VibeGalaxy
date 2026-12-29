"""The owner's panel: version buttons on throwaway repositories. No window, no network."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest

from scripts.painel import Failure, Tasks


def git(root: Path, *args: str) -> str:
    cmd = ["git", *args]
    done = subprocess.run(cmd, cwd=root, capture_output=True, text=True, check=True)
    return done.stdout.strip()


@pytest.fixture
def tasks(tmp_path: Path) -> Tasks:
    root = tmp_path / "project"
    (root / "scripts").mkdir(parents=True)
    # Stands for the real check: refuses when a file called `key.txt` is there.
    (root / "scripts" / "check_secrets.py").write_text(
        "import pathlib, sys; sys.exit(pathlib.Path('key.txt').exists())", encoding="utf-8"
    )
    git(root, "init", "-b", "main")
    git(root, "config", "user.email", "panel@example.test")
    git(root, "config", "user.name", "Panel")
    git(root, "config", "commit.gpgsign", "false")
    found = Tasks(lambda _line: None, root)
    found.save("first")
    return found


def test_saves_everything_once(tasks: Tasks) -> None:
    (tasks.root / "new.txt").write_text("a", encoding="utf-8")
    assert tasks.unsaved() == 1
    with pytest.raises(Failure, match="Escreva"):
        tasks.save("   ")
    tasks.save(' text with "quotes" ')
    assert tasks.unsaved() == 0
    assert git(tasks.root, "log", "-1", "--format=%s") == 'text with "quotes"'
    with pytest.raises(Failure, match="nada novo"):
        tasks.save("again")


def test_a_password_stops_saving_and_sending(tasks: Tasks) -> None:
    before = git(tasks.root, "rev-parse", "HEAD")
    (tasks.root / "key.txt").write_text("x", encoding="utf-8")
    with pytest.raises(Failure, match="senha"):
        tasks.save("oops")
    git(tasks.root, "remote", "add", "origin", "https://example.invalid/x")
    with pytest.raises(Failure, match="senha"):
        tasks.send()
    assert git(tasks.root, "rev-parse", "HEAD") == before


def test_joins_a_branch_and_undoes_a_conflict(tasks: Tasks) -> None:
    root = tasks.root
    page = root / "page.txt"
    page.write_text("base\n", encoding="utf-8")
    tasks.save("base")
    git(root, "switch", "-c", "idea")
    page.write_text("idea\n", encoding="utf-8")
    with pytest.raises(Failure, match="não salvas"):
        tasks.join("idea")
    tasks.save("idea")
    tasks.join("idea")
    assert (tasks.branch(), page.read_text(encoding="utf-8")) == ("main", "idea\n")
    git(root, "switch", "-c", "clash", "HEAD~1")
    page.write_text("clash\n", encoding="utf-8")
    tasks.save("clash")
    with pytest.raises(Failure, match="nada se perdeu"):
        tasks.join("clash")
    assert (tasks.branch(), tasks.unsaved(), page.read_text(encoding="utf-8")) == ("clash", 0, "clash\n")
    for wrong in ("main", "missing", "--help"):
        with pytest.raises(Failure, match="Escolha"):
            tasks.join(wrong)


def test_sends_only_to_a_github_address(tasks: Tasks, tmp_path: Path) -> None:
    with pytest.raises(Failure, match="Falta o endereço"):
        tasks.send()
    for wrong in (
        "",
        "http://github.com/a/b",
        "https://evil.example/a/b",
        "https://github.com/a",
        "--upload-pack=x",
    ):
        with pytest.raises(Failure, match="precisa ser"):
            tasks.set_address(wrong)
    tasks.set_address("https://github.com/someone/project")
    assert tasks.address() == "https://github.com/someone/project"
    shared = tmp_path / "shared.git"
    git(tmp_path, "init", "--bare", str(shared))
    git(tasks.root, "remote", "set-url", "origin", str(shared))
    tasks.send()
    assert git(shared, "rev-parse", "main") == git(tasks.root, "rev-parse", "HEAD")


def test_shows_the_newest_sketch(tasks: Tasks) -> None:
    with pytest.raises(Failure):
        tasks.latest_sketch()
    folder = tasks.root / "design" / "referencias"
    folder.mkdir(parents=True)
    for age, name in ((100, "new-blocos.html"), (0, "old-blocos.html")):
        (folder / name).touch()
        os.utime(folder / name, (age, age))
    assert tasks.latest_sketch().name == "new-blocos.html"


def test_save_and_send_needs_the_address_and_sends(tasks: Tasks, tmp_path: Path) -> None:
    (tasks.root / "new.txt").write_text("a", encoding="utf-8")
    with pytest.raises(Failure, match="Falta o endereço"):
        tasks.save_and_send("first")
    assert tasks.unsaved() == 1  # nothing saved without a place to send it
    shared = tmp_path / "shared.git"
    git(tmp_path, "init", "--bare", str(shared))
    git(tasks.root, "remote", "add", "origin", str(shared))
    tasks.save_and_send("first")
    assert tasks.unsaved() == 0
    assert git(shared, "log", "-1", "--format=%s", "main") == "first"
    tasks.save_and_send("")  # nothing new: sends what was saved


def test_keeps_the_github_app_keys_in_env(tasks: Tasks) -> None:
    env = tasks.root / ".env"
    env.write_text("VG_OTHER=1\nVG_GITHUB_APP_SLUG=old\n", encoding="utf-8")
    with pytest.raises(Failure):
        tasks.set_github_app("vibegalaxy", "", "s3cret")
    tasks.set_github_app("https://github.com/apps/vibegalaxy/", "Iv1.abc", "s3cret")
    assert env.read_text(encoding="utf-8").splitlines() == [
        "VG_OTHER=1",
        "VG_GITHUB_APP_SLUG=vibegalaxy",
        "VG_GITHUB_APP_CLIENT_ID=Iv1.abc",
        "VG_GITHUB_APP_CLIENT_SECRET=s3cret",
    ]


def test_keeps_the_contact_of_the_terms_in_env(tasks: Tasks) -> None:
    env = tasks.root / ".env"
    env.write_text("VG_CONTACT_EMAIL=\n", encoding="utf-8")
    with pytest.raises(Failure):
        tasks.set_contact("VibeGalaxy", "not-an-address")
    tasks.set_contact("  Vibe   Galaxy ", "contato@example.com")
    assert env.read_text(encoding="utf-8").splitlines() == [
        "VG_OPERATOR_NAME=Vibe Galaxy",
        "VG_CONTACT_EMAIL=contato@example.com",
    ]


def test_opens_the_test_guide(tasks: Tasks) -> None:
    with pytest.raises(Failure):
        tasks.test_guide()
    guide = tasks.root / "docs" / "testes" / "roteiro.html"
    guide.parent.mkdir(parents=True)
    guide.write_text("<!DOCTYPE html>", encoding="utf-8")
    assert tasks.test_guide() == guide
    assert (Path(__file__).resolve().parents[1] / "docs" / "testes" / "roteiro.html").exists()


def test_imports_a_catalog_batch_checking_first(tasks: Tasks, monkeypatch: pytest.MonkeyPatch) -> None:
    """Stands for manage.py: prints what it was asked, so the panel keeps the lines and the failure."""
    monkeypatch.setattr("scripts.painel.is_open", lambda _port: True)  # database already on
    (tasks.root / "manage.py").write_text(
        "import sys; print('Prontas para publicar: 2' if '--check' in sys.argv else 'Publicadas: 2');"
        "sys.exit('bad.csv' in sys.argv[2])",
        encoding="utf-8",
    )
    assert tasks.import_catalog(Path("lote.csv"), check=True) == ["Prontas para publicar: 2"]
    assert tasks.import_catalog(Path("lote.csv"), check=False) == ["Publicadas: 2"]
    with pytest.raises(Failure, match="não foi importado"):
        tasks.import_catalog(Path("bad.csv"), check=False)
