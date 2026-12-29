"""Initial catalog in batches (D-095): the spreadsheet becomes community pages, checked first."""

from __future__ import annotations

from io import StringIO
from pathlib import Path

import pytest
from django.core.management import call_command
from django.test import Client
from django.urls import reverse
from django.utils import translation

from apps.catalog import importer
from apps.catalog.models import Product
from apps.catalog.tests.test_publish import web  # noqa: F401 - fixture: no real page is opened
from apps.creators.models import CreatorProfile
from apps.identity.models import User

pytestmark = pytest.mark.django_db

HEADER = ";".join(importer.COLUMNS)
GOOD = (
    "Krita;https://krita.org/;app;media;Pintura digital feita por artistas;"
    '"Pincéis, camadas e animação quadro a quadro. Gratuito e de código aberto.";'
    "Comunidade Krita;comunidade_aberta;gratis;nao;sim;windows,linux;en"
)
BAD = "Sem Nada;não é link;filme;inventada;;curta;;alien;caro;talvez;sim;geladeira;klingon"


def sheet(*rows: str) -> bytes:
    return ("\ufeff" + "\n".join((HEADER, *rows)) + "\n").encode("utf-8")


@pytest.fixture
def admin() -> User:
    return User.objects.create_superuser(email="dono@example.test", password="not-a-secret-pass-1234")


def test_reads_the_sheet_and_explains_each_problem() -> None:
    good, bad = importer.read(sheet(GOOD, BAD))
    assert good.problems == []
    assert good.format == Product.Format.SOFTWARE
    assert good.tri == {"runs_in_browser": "no", "open_source": "yes"}
    assert good.languages == ("en",)
    joined = " | ".join(bad.problems)
    for word in ("link inválido", "formato", "categoria", "frase", "descrição", "quem_fez", "tipo", "preço"):
        assert word in joined
    with pytest.raises(ValueError, match="colunas faltando"):
        importer.read(b"nome;link\nA;https://a.example/\n")


def test_publishes_once_with_the_team_account_and_the_creator_type(admin: User) -> None:
    rows = importer.read(sheet(GOOD, BAD))
    report = importer.publish(rows, admin)
    assert len(report.published) == 1
    assert len(report.failed) == 1
    product = Product.objects.get(official_url_normalized__contains="krita.org")
    assert product.status == Product.Status.PUBLISHED
    assert product.publication_mode == Product.Mode.COMMUNITY
    assert product.submitted_by is not None
    assert product.submitted_by.email == importer.TEAM_EMAIL
    assert product.creator is not None
    assert product.creator.kind == CreatorProfile.Kind.UNCLAIMED
    assert product.creator.display_name == "Comunidade Krita"
    assert product.creator.classification == CreatorProfile.Classification.OSS_COMMUNITY
    again = importer.publish(importer.read(sheet(GOOD)), admin)  # the same file twice: nothing new
    assert again.published == []
    assert "já está no site" in again.skipped[0]
    assert Product.objects.filter(official_url_normalized__contains="krita.org").count() == 1


def test_team_pages_say_who_published(admin: User) -> None:
    importer.publish(importer.read(sheet(GOOD)), admin)
    with translation.override("pt-br"):
        page = Client().get(reverse("catalog:product", args=["krita"]))
    html = page.content.decode()
    assert "Equipe VibeGalaxy" in html
    assert "Publicada pela equipe do VibeGalaxy" in html
    assert "Uma pessoa do VibeGalaxy" not in html


def test_command_checks_without_creating(admin: User, tmp_path: Path) -> None:
    path = tmp_path / "lote.csv"
    path.write_bytes(sheet(GOOD, BAD))
    out = StringIO()
    call_command("vg_import_catalog", str(path), "--check", stdout=out)
    assert "Prontas para publicar: 1" in out.getvalue()
    assert "Com problema (não entram): 1" in out.getvalue()
    assert not Product.objects.exists()
    out = StringIO()
    call_command("vg_import_catalog", str(path), stdout=out)
    assert "Publicadas: 1" in out.getvalue()


@pytest.mark.parametrize(
    "path", sorted((Path(__file__).resolve().parents[3] / "docs" / "catalogo").glob("lote-*.csv")), ids=str
)
def test_every_batch_is_ready(path: Path) -> None:
    """The real files in docs/catalogo: every row must pass, so the panel never stops halfway."""
    rows = importer.read(path.read_bytes())
    assert len(rows) == 50
    assert [row.name for row in rows if row.problems] == []
    assert len({row.link.lower() for row in rows}) == 50
