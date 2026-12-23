"""Example creations, collections and recommendations for the local database only (never in production).

Ten well-known open projects from GitHub, chosen to cover every case the site shows: the four
kinds (app, file, game, book), every creator classification, official and community pages,
with and without the Verified badge, free and paid with a sales link, the highlight, the
discoveries of the week and one waiting in the moderation queue.

Nothing is fetched from the internet and nobody is contacted: the texts are written here.
In the local database we pretend the authors agreed; the real site asks them first.

    python manage.py vg_examples            # creates them (once)
    python manage.py vg_examples --remove   # removes them
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand, CommandError, CommandParser
from django.db import transaction

from apps.catalog import services
from apps.catalog.models import Need, Product
from apps.collections import services as collections
from apps.collections.models import Collection
from apps.creators import services as creators
from apps.creators.models import CreatorProfile
from apps.discovery.beta import EXAMPLES_DOMAIN
from apps.engagement import services as engagement
from apps.engagement.models import Recommendation
from apps.identity.models import Level, User
from apps.moderation import services as moderation
from apps.moderation.models import ModerationCase

DOMAIN = EXAMPLES_DOMAIN  # reserved: an e-mail here can never be delivered
TEAM = f"equipe@{DOMAIN}"
READER = f"leitora@{DOMAIN}"


@dataclass(frozen=True)
class Example:
    handle: str
    author: str
    classification: str
    link: str
    name: str
    format: str
    need: str
    tagline: str
    description: str
    price: str = "free"
    platforms: tuple[str, ...] = ()
    tri: dict[str, str] = field(default_factory=dict)
    extra: tuple[str, ...] = ()
    sales: str = ""
    languages: tuple[str, ...] = ("en",)
    credit: str = ""  # community page: published by someone else, made by these people
    verified: bool = True
    end: str = "live"  # live | waiting
    highlight: bool = False
    pick: bool = False


EXAMPLES = (
    Example(
        "excalidraw",
        "Excalidraw",
        "startup",
        "https://excalidraw.com/",
        "Excalidraw",
        "software",
        "business",
        "Quadro branco virtual para desenhar diagramas com cara de feitos à mão",
        "Desenhe diagramas, esquemas e rascunhos direto no navegador, com traço de desenho à mão. "
        "Dá para desenhar junto com outras pessoas ao vivo e exportar em PNG ou SVG. O código é "
        "aberto, sob licença MIT.",
        price="freemium",
        platforms=("web",),
        tri={"runs_in_browser": "yes", "open_source": "yes", "needs_install": "no", "needs_signup": "no"},
        extra=("https://github.com/excalidraw/excalidraw",),
        highlight=True,
    ),
    Example(
        "localsend",
        "LocalSend",
        "indie_team",
        "https://localsend.org/",
        "LocalSend",
        "software",
        "routine",
        "Envie arquivos entre aparelhos próximos, sem internet e sem conta",
        "Compartilha arquivos e mensagens entre celulares e computadores na mesma rede, sem passar "
        "por servidores de fora. Funciona em Windows, macOS, Linux, Android e iPhone. Código aberto, "
        "licença MIT.",
        platforms=("windows", "macos", "linux", "android", "ios"),
        tri={"open_source": "yes", "needs_signup": "no", "works_offline": "yes"},
        extra=("https://github.com/localsend/localsend",),
        pick=True,
    ),
    Example(
        "godotengine",
        "Godot Engine",
        "oss_community",
        "https://godotengine.org/",
        "Godot",
        "software",
        "programming",
        "Motor de jogos 2D e 3D, gratuito e de código aberto",
        "Ferramenta completa para criar jogos 2D e 3D, com editor visual, linguagem própria "
        "(GDScript) e exportação para computador, celular e web. Mantido por uma comunidade, sob "
        "licença MIT.",
        platforms=("windows", "macos", "linux"),
        tri={"open_source": "yes", "needs_signup": "no", "works_offline": "yes"},
        extra=("https://github.com/godotengine/godot",),
        pick=True,
    ),
    Example(
        "microsoft",
        "Microsoft",
        "established",
        "https://code.visualstudio.com/",
        "Visual Studio Code",
        "software",
        "programming",
        "Editor de código leve, com extensões para quase qualquer linguagem",
        "Editor de código com depuração, Git integrado, terminal e um grande catálogo de extensões. "
        "Roda em Windows, macOS e Linux, e também no navegador pelo vscode.dev.",
        platforms=("windows", "macos", "linux", "web"),
        tri={"needs_signup": "no"},
        extra=("https://github.com/microsoft/vscode",),
    ),
    Example(
        "laurentcozic",
        "Laurent Cozic",
        "solo",
        "https://joplinapp.org/",
        "Joplin",
        "software",
        "routine",
        "Anotações e listas de tarefas com sincronização e criptografia",
        "Aplicativo de notas em Markdown que organiza cadernos, listas de tarefas e anexos. "
        "Sincroniza com vários serviços de nuvem e pode criptografar tudo de ponta a ponta. "
        "Código aberto, licença AGPL-3.0.",
        platforms=("windows", "macos", "linux", "android", "ios"),
        tri={"open_source": "yes", "works_offline": "yes"},
        extra=("https://github.com/laurent22/joplin",),
        end="waiting",
    ),
    Example(
        "gabrielecirulli",
        "Gabriele Cirulli",
        "solo",
        "https://play2048.co/",
        "2048",
        "game",
        "puzzle",
        "Junte os números iguais até chegar ao 2048",
        "Quebra-cabeça de deslizar peças: junte duas peças com o mesmo número para dobrar o valor "
        "e tente chegar a 2048. Roda no navegador, no computador ou no celular. Código aberto, "
        "licença MIT.",
        platforms=("web",),
        tri={"runs_in_browser": "yes", "open_source": "yes", "needs_install": "no", "needs_signup": "no"},
        extra=("https://github.com/gabrielecirulli/2048",),
        pick=True,
    ),
    Example(
        "anuke",
        "Anuke",
        "solo",
        "https://mindustrygame.github.io/",
        "Mindustry",
        "game",
        "strategy",
        "Estratégia com fábricas, esteiras e defesa de torres",
        "Monte linhas de produção, leve recursos por esteiras e defenda a base de ondas de "
        "inimigos. A versão do Steam é paga; o código é aberto (GPL-3.0) e há versões gratuitas "
        "no GitHub.",
        price="paid",
        platforms=("windows", "macos", "linux", "android", "ios"),
        tri={"open_source": "yes", "works_offline": "yes"},
        extra=("https://github.com/Anuken/Mindustry",),
        sales="https://store.steampowered.com/app/1127400/Mindustry/",
    ),
    Example(
        "getify",
        "Kyle Simpson",
        "solo",
        "https://github.com/getify/You-Dont-Know-JS",
        "You Don't Know JS Yet",
        "book",
        "learning",
        "Série de livros para entender o JavaScript a fundo",
        "Livros sobre como o JavaScript funciona por dentro: escopos, closures, objetos, tipos e "
        "programação assíncrona. Leitura gratuita no GitHub; também existe em versão impressa.",
        verified=False,
    ),
    Example(
        "",
        "",
        "",
        "https://git-scm.com/book/",
        "Pro Git",
        "book",
        "programming",
        "O livro completo sobre Git, gratuito e traduzido para vários idiomas",
        "Ensina Git do básico ao avançado: commits, ramos, trabalho em equipe, GitHub e o "
        "funcionamento interno. Licença Creative Commons, leitura gratuita on-line.",
        languages=("en", "pt-BR", "es"),
        extra=("https://github.com/progit/progit2",),
        credit="Scott Chacon e Ben Straub",
        verified=False,
    ),
    Example(
        "rsms",
        "Rasmus Andersson",
        "solo",
        "https://rsms.me/inter/",
        "Inter",
        "file",
        "media",
        "Família de fontes feita para telas, gratuita e aberta",
        "Fonte sem serifa desenhada para ficar legível em telas, com muitos pesos e recursos "
        "tipográficos. Licença SIL Open Font License: pode ser usada em projetos pessoais e "
        "comerciais.",
        tri={"open_source": "yes"},
        extra=("https://github.com/rsms/inter",),
        pick=True,
    ),
)


def _account(email: str, group: str = "") -> User:
    user = User.objects.create_user(email=email, password=None)
    if group:
        user.groups.add(Group.objects.get(name=group))
    return user


def _author(example: Example) -> User:
    user = _account(f"{example.handle}@{DOMAIN}")
    profile = creators.ensure_personal_profile(user)
    changes = creators.ProfileChanges(example.author, example.handle, classification=example.classification)
    creators.update_profile(profile, changes, actor=user)
    return user


def _publish(example: Example, team: User, reader: User) -> Product:
    official = not example.credit
    user = _author(example) if official else reader
    money = "sells" if example.sales else ""
    product, _ = services.start(user, example.link, mine=official, money=money, sales_url=example.sales)
    changes = services.DraftChanges(
        link=product.official_url,
        name=example.name,
        format=example.format,
        tagline=example.tagline,
        description=example.description,
        language="pt-br",
        price_model=example.price,
        macros="no" if example.format == "file" else "unknown",
        credit=example.credit,
        money=money,
        sales_url=example.sales,
        extra_links=example.extra,
        platforms=example.platforms,
        content_languages=example.languages,
        tri=example.tri,
        needs=(str(Need.objects.get(key=example.need).pk),),
    )
    product = services.save_draft(product, changes, actor=user)
    if official and example.verified and "page_code" in services.proof_methods(product):
        product = services.ask_proof_review(product, "page_code", "", actor=user)
    product = services.submit(product, actor=user)
    if example.end == "live":
        case = moderation.queue().get(target_id=product.pk)
        moderation.decide(case, "approve", "meets_rules", actor_id=team.pk, note="")
        product.refresh_from_db()
    if example.highlight:
        services.set_featured(product, True, actor_id=team.pk)
    if example.pick:
        services.set_picked(product, True, actor_id=team.pk)
    return product


def _offline() -> Any:
    """No outside page is opened: every check of a link answers "could not open"."""
    from apps.integrations.services import FetchRefused

    return patch("apps.integrations.services.fetch", side_effect=FetchRefused("unreachable"))


COLLECTIONS = (
    (
        "Para tirar ideias do papel",
        "Ferramentas abertas para desenhar, programar e dar forma a um projeto, do rascunho ao jogo pronto.",
        (
            ("Excalidraw", "Para rabiscar a ideia antes de qualquer outra coisa."),
            ("Godot", "Quando a ideia é um jogo: completo e sem custo."),
            ("Visual Studio Code", "O editor que a maior parte das pessoas usa para programar."),
            ("Inter", "Uma fonte bonita e gratuita para dar acabamento."),
        ),
        True,
    ),
    (
        "Jogos para uma pausa",
        "Partidas curtas ou longas, feitas por criadores independentes.",
        (
            ("2048", "Cinco minutos e você entende por que tanta gente jogou."),
            ("Mindustry", "Para quem gosta de planejar fábricas e defender a base."),
        ),
        False,
    ),
    (
        "Aprender programação de graça",
        "Livros e ferramentas abertos para começar ou ir mais fundo.",
        (
            ("You Don't Know JS Yet", "Para entender JavaScript de verdade, sem pressa."),
            ("Pro Git", "Tudo sobre Git, também em português."),
            ("Visual Studio Code", "Para praticar o que os livros ensinam."),
        ),
        False,
    ),
)

# (who recommends, what, why); "novato" is a new account: waits for the team.
RECOMMENDATIONS = (
    ("leitora", "2048", "Joguei no intervalo do trabalho e perdi a noção do tempo. Simples e viciante."),
    (
        "leitora",
        "Excalidraw",
        "Uso para explicar ideias em reunião: parece desenho à mão e todo mundo entende.",
    ),
    (
        "leitora",
        "LocalSend",
        "Passo fotos do celular para o computador sem cabo e sem internet. Resolveu minha vida.",
    ),
    ("excalidraw", "Inter", "Fonte muito legível em tela pequena; usamos em vários projetos."),
    ("getify", "Pro Git", "O melhor material gratuito para aprender Git de verdade."),
    ("getify", "Visual Studio Code", "Leve, com extensão para tudo, e funciona até no navegador."),
    ("gabrielecirulli", "Excalidraw", "Ótimo para esboçar telas antes de programar."),
    ("rsms", "LocalSend", "Simples, rápido e sem cadastro. Do jeito que deveria ser."),
    ("anuke", "Godot", "Leve, aberto e com uma comunidade que ajuda de verdade."),
    ("anuke", "2048", "Um clássico. Ótimo exemplo de jogo simples bem-feito."),
    ("novato", "LocalSend", "Muito bom para mandar arquivos entre o celular e o notebook."),
)


def _collections(team: User, made: dict[str, Product]) -> None:
    for title, about, entries, featured in COLLECTIONS:
        collection = collections.create(team, title, about, language="pt-br")
        for name, note in entries:
            collections.add(collection, team, made[name], note)
        collections.set_status(collection, team, Collection.Status.PUBLISHED)
        if featured:
            collections.set_featured(collection, team, True)


def _recommendations(made: dict[str, Product]) -> None:
    people = {u.email.split("@")[0]: u for u in User.objects.filter(email__endswith=f"@{DOMAIN}")}
    newcomer = _account(f"novato@{DOMAIN}")
    creators.update_profile(
        creators.ensure_personal_profile(newcomer),
        creators.ProfileChanges("Pessoa Nova", "novato"),
        actor=newcomer,
    )
    people["novato"] = newcomer
    for who, what, why in RECOMMENDATIONS:
        user = people[who]
        if who != "novato" and user.level != Level.STANDARD:
            user.level = Level.STANDARD
            user.save(update_fields=["level"])
        engagement.recommend(user, made[what], why, "pt-br")


class Command(BaseCommand):
    help = "Creates (or removes) example creations in the local database."

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument("--remove", action="store_true", help="Remove the examples.")

    def handle(self, *args: Any, **options: Any) -> None:
        if settings.ENV == "prod":
            raise CommandError("Examples are only for the local database.")
        if options["remove"]:
            self._remove()
            return
        if User.objects.filter(email=TEAM).exists():
            self.stdout.write("Os exemplos já existem. Para criar de novo, remova-os antes.")
            return
        with transaction.atomic(), _offline():
            team = _account(TEAM, "moderator")
            team.groups.add(Group.objects.get(name="curator"))
            creators.ensure_personal_profile(team)
            reader = _account(READER)
            reader.level = Level.STANDARD  # community pages need a Standard account
            reader.save(update_fields=["level"])
            creators.update_profile(
                creators.ensure_personal_profile(reader),
                creators.ProfileChanges("Leitora Exemplo", "leitora"),
                actor=reader,
            )
            made = [_publish(example, team, reader) for example in EXAMPLES]
            # Nothing was really checked: no warning about links that "did not open".
            Product.objects.filter(pk__in=[p.pk for p in made]).update(link_ok=None, link_checked_at=None)
            by_name = {p.name: p for p in made}
            _collections(team, by_name)
            _recommendations(by_name)
        live = sum(1 for p in made if p.status == Product.Status.PUBLISHED)
        self.stdout.write(
            f"Pronto: {live} criações no ar, {len(COLLECTIONS)} coleções"
            f" e {len(RECOMMENDATIONS)} recomendações;"
            f" {len(made) - live} criação e 1 recomendação esperando na fila da equipe."
        )

    def _remove(self) -> None:
        users = User.objects.filter(email__endswith=f"@{DOMAIN}")
        if not users.exists():
            self.stdout.write("Não há exemplos para remover.")
            return
        with transaction.atomic():
            products = Product.objects.filter(submitted_by__in=users)
            authors = set(products.values_list("creator_id", flat=True))
            cases = ModerationCase.objects.filter(
                target_type=services.TARGET, target_id__in=products.values("pk")
            )
            cases.delete()
            recs = Recommendation.objects.filter(user__in=users)
            ModerationCase.objects.filter(
                target_type=engagement.TARGET, target_id__in=recs.values("pk")
            ).delete()
            recs.delete()
            Collection.objects.filter(author__in=users).delete()
            products.delete()
            CreatorProfile.objects.filter(pk__in=authors - {None}).delete()
            CreatorProfile.objects.filter(personal_user__in=users).delete()
            users.delete()
        self.stdout.write("Exemplos removidos.")
