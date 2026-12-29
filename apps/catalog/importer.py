"""Initial catalog in batches (D-095): a spreadsheet the team fills in becomes community pages.

The file is a CSV saved by Excel (UTF-8, ";" between columns) with the header of
`docs/catalogo/lote-01.csv`. Every row goes through the same path as a person publishing a
community page: link and duplicate checks, the checklist, and a decision recorded by moderation.
`check` reads the file and reports, without creating anything.
"""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass, field

from django.db import transaction

from apps.catalog import services
from apps.catalog.models import (
    CONTENT_LANGUAGES,
    DESCRIPTION_MAX,
    DESCRIPTION_MIN,
    NAME_MAX,
    PLATFORMS,
    TAGLINE_MAX,
    Need,
    Product,
)
from apps.creators import services as creators
from apps.creators.models import CreatorProfile
from apps.identity.models import Level, User
from apps.moderation import services as moderation

TEAM_EMAIL = services.TEAM_EMAIL  # reserved domain: never delivered, never a person
COLUMNS = (
    "nome",
    "link",
    "formato",
    "categoria",
    "frase",
    "descricao",
    "quem_fez",
    "tipo",
    "preco",
    "navegador",
    "codigo_aberto",
    "plataformas",
    "idiomas",
)
FORMATS = {
    "app": Product.Format.SOFTWARE,
    "planilha": Product.Format.FILE,
    "arquivo": Product.Format.FILE,
    "jogo": Product.Format.GAME,
    "livro": Product.Format.BOOK,
}
KINDS = {
    "": "",
    "solo": CreatorProfile.Classification.SOLO,
    "equipe_indie": CreatorProfile.Classification.INDIE_TEAM,
    "startup": CreatorProfile.Classification.STARTUP,
    "comunidade_aberta": CreatorProfile.Classification.OSS_COMMUNITY,
    "empresa": CreatorProfile.Classification.ESTABLISHED,
}
PRICES = {
    "": Product.Price.UNKNOWN,
    "gratis": Product.Price.FREE,
    "gratis_com_extras": Product.Price.FREEMIUM,
    "pago": Product.Price.PAID,
    "assinatura": Product.Price.SUBSCRIPTION,
    "pague_quanto_quiser": Product.Price.DONATION,
}
YES_NO = {"": "unknown", "sim": "yes", "nao": "no", "não": "no"}
CREDIT_MAX = 60
NOTE = "Catálogo inicial (D-095)"


@dataclass
class Row:
    line: int
    name: str
    link: str
    format: str = ""
    need: str = ""
    tagline: str = ""
    description: str = ""
    credit: str = ""
    kind: str = ""
    price: str = Product.Price.UNKNOWN
    tri: dict[str, str] = field(default_factory=dict)
    platforms: tuple[str, ...] = ()
    languages: tuple[str, ...] = ()
    problems: list[str] = field(default_factory=list)


@dataclass
class Report:
    published: list[str] = field(default_factory=list)
    waiting: list[str] = field(default_factory=list)  # queue full: stays for the team to read
    skipped: list[str] = field(default_factory=list)  # already on the site or removed before
    failed: list[str] = field(default_factory=list)

    def lines(self) -> list[str]:
        out = [
            f"Publicadas: {len(self.published)}",
            f"Na fila de revisão: {len(self.waiting)}",
            f"Puladas (já estão no site): {len(self.skipped)}",
            f"Com problema: {len(self.failed)}",
        ]
        out += [f"  pulada: {item}" for item in self.skipped]
        out += [f"  na fila: {item}" for item in self.waiting]
        out += [f"  problema: {item}" for item in self.failed]
        return out


def read(raw: bytes) -> list[Row]:
    """Parse and validate every row; problems are kept in the row, nothing is raised."""
    text = raw.decode("utf-8-sig")
    dialect = ";" if text.split("\n", 1)[0].count(";") >= text.split("\n", 1)[0].count(",") else ","
    reader = csv.DictReader(io.StringIO(text), delimiter=dialect)
    missing = [name for name in COLUMNS if name not in (reader.fieldnames or [])]
    if missing:
        raise ValueError("colunas faltando: " + ", ".join(missing))
    needs = set(Need.objects.values_list("key", flat=True))
    rows, seen = [], set()
    for number, record in enumerate(reader, start=2):
        value = {key: " ".join((record.get(key) or "").split()) for key in COLUMNS}
        if not any(value.values()):
            continue
        row = Row(number, value["nome"], value["link"])
        _fill(row, value, needs)
        if row.link.lower() in seen:
            row.problems.append("link repetido na planilha")
        seen.add(row.link.lower())
        rows.append(row)
    return rows


def _fill(row: Row, value: dict[str, str], needs: set[str]) -> None:
    def pick(table: dict[str, str], key: str, label: str) -> str:
        answer = table.get(value[key].lower())
        if answer is None:
            row.problems.append(f"{label} desconhecido: {value[key]}")
            return ""
        return answer

    if not row.name or len(row.name) > NAME_MAX:
        row.problems.append(f"nome vazio ou com mais de {NAME_MAX} letras")
    try:
        services.clean_link(row.link, "link")
    except services.PublishRefused:
        row.problems.append("link inválido")
    row.format = pick(dict(FORMATS), "formato", "formato")
    row.need = value["categoria"].lower()
    if row.need not in needs:
        row.problems.append(f"categoria desconhecida: {value['categoria']}")
    row.tagline, row.description, row.credit = value["frase"], value["descricao"], value["quem_fez"]
    if not row.tagline or len(row.tagline) > TAGLINE_MAX:
        row.problems.append(f"frase vazia ou com mais de {TAGLINE_MAX} letras")
    if not DESCRIPTION_MIN <= len(row.description) <= DESCRIPTION_MAX:
        row.problems.append(f"descrição precisa ter de {DESCRIPTION_MIN} a {DESCRIPTION_MAX} letras")
    if not row.credit or len(row.credit) > CREDIT_MAX:
        row.problems.append(f"quem_fez vazio ou com mais de {CREDIT_MAX} letras")
    row.kind = pick(dict(KINDS), "tipo", "tipo")
    row.price = pick(dict(PRICES), "preco", "preço") or Product.Price.UNKNOWN
    row.tri = {
        "runs_in_browser": pick(YES_NO, "navegador", "navegador") or "unknown",
        "open_source": pick(YES_NO, "codigo_aberto", "codigo_aberto") or "unknown",
    }
    platforms = [item.strip().lower() for item in value["plataformas"].split(",") if item.strip()]
    row.platforms = tuple(item for item in platforms if item in PLATFORMS)
    if len(row.platforms) != len(platforms):
        row.problems.append("plataforma desconhecida: " + value["plataformas"])
    languages = {key.lower(): key for key in CONTENT_LANGUAGES}
    asked = [item.strip().lower() for item in value["idiomas"].split(",") if item.strip()]
    row.languages = tuple(languages[item] for item in asked if item in languages)
    if len(row.languages) != len(asked):
        row.problems.append("idioma desconhecido: " + value["idiomas"])


def blocked(row: Row) -> str:
    """Why the site would refuse this link now ("" = free to publish)."""
    try:
        link = services.clean_link(row.link, "link")
        services.refuse_duplicate(link.normalized)
        services.refuse_removed(link.normalized)
    except services.PublishRefused as refused:
        return {"duplicate": "já está no site", "duplicate_waiting": "já está esperando revisão"}.get(
            refused.code, "foi removida antes"
        )
    return ""


def team_account() -> User:
    """The account the batches are published from ("Equipe VibeGalaxy"); created once."""
    user = User.objects.filter(email=TEAM_EMAIL).first()
    if user is None:
        user = User.objects.create_user(email=TEAM_EMAIL, password=None)
    if user.level != Level.STANDARD:
        User.objects.filter(pk=user.pk).update(level=Level.STANDARD)
        user.refresh_from_db()
    return user


def default_approver() -> User | None:
    return (
        User.objects.filter(is_superuser=True, is_active=True)
        .exclude(email=TEAM_EMAIL)
        .order_by("pk")
        .first()
    )


def publish(rows: list[Row], approver: User) -> Report:
    """Publish the valid rows. Running the same file again only publishes what is missing."""
    team = team_account()
    report = Report()
    for row in rows:
        label = f"linha {row.line} · {row.name}"
        if row.problems:
            report.failed.append(f"{label}: " + "; ".join(row.problems))
            continue
        reason = blocked(row)
        if reason:
            report.skipped.append(f"{label}: {reason}")
            continue
        try:
            product = _publish_one(row, team, approver)
        except (services.PublishRefused, moderation.ModerationRefused) as refused:
            report.failed.append(f"{label}: recusada ({refused.code})")
            continue
        (report.published if product.status == Product.Status.PUBLISHED else report.waiting).append(label)
    return report


def _publish_one(row: Row, team: User, approver: User) -> Product:
    product, _created = services.start(team, row.link, mine=False, language="pt-br")
    changes = services.DraftChanges(
        link=product.official_url,
        name=row.name,
        format=row.format,
        tagline=row.tagline,
        description=row.description,
        language="pt-br",
        price_model=row.price,
        macros="no" if row.format == Product.Format.FILE else "unknown",
        credit=row.credit,
        platforms=row.platforms,
        content_languages=row.languages,
        tri=row.tri,
        needs=(str(Need.objects.get(key=row.need).pk),),
    )
    with transaction.atomic():
        product = services.save_draft(product, changes, actor=team)
        product = services.submit(product, actor=team)
        if product.status != Product.Status.IN_REVIEW:
            return product
        case = moderation.Case.objects.get(pk=product.review_case_id or 0)
        moderation.decide(case, "approve", "meets_rules", actor_id=approver.pk, note=NOTE)
        product.refresh_from_db()
        creator = product.creator
        if row.kind and creator is not None and creator.classification != row.kind:
            creators.correct_classification(creator, row.kind, actor=approver, note=NOTE)
    return product
