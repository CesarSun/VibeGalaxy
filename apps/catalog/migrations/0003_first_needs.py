"""The first list, approved by the owner (D-082). From here on the team changes it in
Administration > Categories, so this never runs over their changes: existing keys are kept."""

from typing import Any

from django.db import migrations

# kind, key, (en, pt-br, es), examples (en, pt-br, es)
FIRST = [
    (
        "need",
        "money",
        ("Take care of money", "Cuidar do dinheiro", "Cuidar el dinero"),
        (
            "expense tracking, budget, investments",
            "controle de gastos, orçamento, investimentos",
            "control de gastos, presupuesto, inversiones",
        ),
    ),
    (
        "need",
        "routine",
        ("Organize your routine", "Organizar a rotina", "Organizar la rutina"),
        (
            "tasks, calendar, notes, personal files",
            "tarefas, agenda, notas, arquivos pessoais",
            "tareas, agenda, notas, archivos personales",
        ),
    ),
    (
        "need",
        "business",
        ("Run a business", "Tocar um negócio", "Llevar un negocio"),
        (
            "sales, customers, stock, proposals",
            "vendas, clientes, estoque, propostas",
            "ventas, clientes, inventario, propuestas",
        ),
    ),
    (
        "need",
        "learning",
        ("Study and learn", "Estudar e aprender", "Estudiar y aprender"),
        (
            "languages, exams, courses, programming for beginners",
            "idiomas, provas, cursos, programação para iniciantes",
            "idiomas, exámenes, cursos, programación para principiantes",
        ),
    ),
    (
        "need",
        "writing",
        ("Write and publish", "Escrever e publicar", "Escribir y publicar"),
        (
            "books, texts, blogs, resumes",
            "livros, textos, blogs, currículos",
            "libros, textos, blogs, currículums",
        ),
    ),
    (
        "need",
        "media",
        ("Create images, video and sound", "Criar imagem, vídeo e som", "Crear imagen, video y sonido"),
        (
            "photo editing, design, video, music",
            "edição de fotos, design, vídeo, música",
            "edición de fotos, diseño, video, música",
        ),
    ),
    (
        "need",
        "programming",
        ("Program", "Programar", "Programar"),
        (
            "tools for people who make sites, apps and systems",
            "ferramentas para quem faz sites, apps e sistemas",
            "herramientas para quien hace sitios, apps y sistemas",
        ),
    ),
    (
        "need",
        "automation",
        ("Automate tasks", "Automatizar tarefas", "Automatizar tareas"),
        (
            "bots, integrations, repeated tasks",
            "robôs, integrações, tarefas repetidas",
            "bots, integraciones, tareas repetidas",
        ),
    ),
    (
        "need",
        "health",
        ("Take care of your health", "Cuidar da saúde", "Cuidar la salud"),
        (
            "workouts, food, sleep, habits",
            "treino, alimentação, sono, hábitos",
            "ejercicio, alimentación, sueño, hábitos",
        ),
    ),
    (
        "need",
        "home",
        ("Home and family", "Casa e família", "Casa y familia"),
        (
            "recipes, shopping, children, pets, trips",
            "receitas, compras, filhos, animais, viagens",
            "recetas, compras, hijos, mascotas, viajes",
        ),
    ),
    (
        "need",
        "people",
        ("Meet people", "Encontrar pessoas", "Encontrar personas"),
        (
            "communities, events, chats",
            "comunidades, eventos, conversas",
            "comunidades, eventos, conversaciones",
        ),
    ),
    (
        "need",
        "fun",
        ("Have fun", "Se divertir", "Divertirse"),
        (
            "hobbies, curiosities, fans, reading fiction",
            "passatempos, curiosidades, fãs, leitura de ficção",
            "pasatiempos, curiosidades, fans, lectura de ficción",
        ),
    ),
    ("genre", "action", ("Action", "Ação", "Acción"), None),
    ("genre", "puzzle", ("Puzzle", "Quebra-cabeça", "Rompecabezas"), None),
    ("genre", "strategy", ("Strategy", "Estratégia", "Estrategia"), None),
    ("genre", "adventure", ("Adventure", "Aventura", "Aventura"), None),
    ("genre", "racing-sports", ("Racing and sports", "Corrida e esportes", "Carreras y deportes"), None),
    ("genre", "cards-board", ("Cards and board", "Cartas e tabuleiro", "Cartas y tablero"), None),
    ("genre", "casual", ("Casual", "Casual", "Casual"), None),
]
LANGUAGES = ("en", "pt-br", "es")


def add(apps: Any, schema_editor: Any) -> None:
    need = apps.get_model("catalog", "Need")
    positions = {"need": 0, "genre": 0}
    for kind, key, names, hints in FIRST:
        need.objects.get_or_create(
            key=key,
            defaults={
                "kind": kind,
                "names": dict(zip(LANGUAGES, names, strict=True)),
                "hints": dict(zip(LANGUAGES, hints or ("", "", ""), strict=True)),
                "position": positions[kind],
            },
        )
        positions[kind] += 1


class Migration(migrations.Migration):
    dependencies = [("catalog", "0002_needs")]

    operations = [migrations.RunPython(add, migrations.RunPython.noop)]
