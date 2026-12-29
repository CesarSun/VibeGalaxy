"""Import a batch of the initial catalog (D-095). Panel: "Importar lote do catálogo".

manage.py vg_import_catalog docs/catalogo/lote-01.csv --check   # reads and reports only
manage.py vg_import_catalog docs/catalogo/lote-01.csv           # publishes
"""

from __future__ import annotations

from pathlib import Path

from django.core.management.base import BaseCommand, CommandError, CommandParser

from apps.catalog import importer
from apps.identity.models import User


class Command(BaseCommand):
    help = "Publish a batch of community pages from a CSV spreadsheet (initial catalog)."

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument("file")
        parser.add_argument("--check", action="store_true", help="read and report, create nothing")
        parser.add_argument("--approver", default="", help="e-mail of the team account that approves")

    def handle(self, *args: object, **options: object) -> None:
        path = Path(str(options["file"]))
        if not path.is_file():
            raise CommandError(f"Arquivo não encontrado: {path}")
        try:
            rows = importer.read(path.read_bytes())
        except (UnicodeDecodeError, ValueError) as error:
            raise CommandError(f"Não consegui ler a planilha: {error}") from error
        if options["check"]:
            self._check(rows)
            return
        email = str(options["approver"] or "")
        approver = User.objects.filter(email__iexact=email).first() if email else importer.default_approver()
        if approver is None or approver.email == importer.TEAM_EMAIL:
            raise CommandError("Não achei a conta que aprova (um administrador).")
        report = importer.publish(rows, approver)
        for line in report.lines():
            self.stdout.write(line)
        self.stdout.write(self.style.SUCCESS("Lote importado."))

    def _check(self, rows: list[importer.Row]) -> None:
        bad = [row for row in rows if row.problems]
        taken = [(row, reason) for row in rows if not row.problems and (reason := importer.blocked(row))]
        self.stdout.write(f"Linhas na planilha: {len(rows)}")
        self.stdout.write(f"Prontas para publicar: {len(rows) - len(bad) - len(taken)}")
        self.stdout.write(f"Já estão no site (serão puladas): {len(taken)}")
        self.stdout.write(f"Com problema (não entram): {len(bad)}")
        for row, reason in taken:
            self.stdout.write(f"  pulada: linha {row.line} · {row.name}: {reason}")
        for row in bad:
            self.stdout.write(f"  problema: linha {row.line} · {row.name}: " + "; ".join(row.problems))
