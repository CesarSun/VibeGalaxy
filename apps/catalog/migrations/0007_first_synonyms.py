"""Words people use for the first categories (guided answer on Explore, D-088). The team
edits them in Administration > Categories; this only fills what is still empty."""

from __future__ import annotations

from typing import Any

from django.db import migrations

WORDS: dict[str, dict[str, str]] = {
    "money": {
        "pt-br": "contas, finanças, gastos, dívidas, economizar, salário, boletos, poupança",
        "en": "bills, finances, expenses, debt, savings, budget, salary",
        "es": "cuentas, finanzas, gastos, deudas, ahorrar, presupuesto, sueldo",
    },
    "routine": {
        "pt-br": "organizar, produtividade, lembretes, planejamento, lista, compromissos",
        "en": "organize, productivity, reminders, planning, to-do, schedule",
        "es": "organizar, productividad, recordatorios, planificación, pendientes",
    },
    "business": {
        "pt-br": "empresa, loja, vender, faturamento, empreender, freelancer, orçamento",
        "en": "company, shop, sell, invoices, freelancer, startup",
        "es": "empresa, tienda, vender, facturas, emprender, autónomo",
    },
    "learning": {
        "pt-br": "estudo, escola, faculdade, concurso, vestibular, inglês, aprender",
        "en": "study, school, college, exam, english, learn",
        "es": "estudio, escuela, universidad, examen, inglés, aprender",
    },
    "writing": {
        "pt-br": "escrever, redação, livro, autor, texto, publicar",
        "en": "write, essay, book, author, text, publish",
        "es": "escribir, redacción, libro, autor, texto, publicar",
    },
    "media": {
        "pt-br": "foto, imagem, vídeo, música, desenho, editar, arte",
        "en": "photo, image, video, music, drawing, edit, art",
        "es": "foto, imagen, vídeo, música, dibujo, editar, arte",
    },
    "programming": {
        "pt-br": "código, desenvolvedor, programador, api, site, aplicativo",
        "en": "code, developer, programmer, api, website, app",
        "es": "código, desarrollador, programador, api, sitio, aplicación",
    },
    "automation": {
        "pt-br": "automação, automático, robô, planilha automática, bot",
        "en": "automation, automatic, robot, bot, workflow",
        "es": "automatización, automático, robot, bot, flujo",
    },
    "health": {
        "pt-br": "saúde, academia, dieta, exercício, emagrecer, dormir, remédio",
        "en": "health, gym, diet, exercise, sleep, fitness",
        "es": "salud, gimnasio, dieta, ejercicio, dormir",
    },
    "home": {
        "pt-br": "casa, família, cozinha, receita, mercado, filhos, pet, viagem",
        "en": "home, family, kitchen, recipe, groceries, kids, pet, travel",
        "es": "casa, familia, cocina, receta, compras, hijos, mascota, viaje",
    },
    "people": {
        "pt-br": "amigos, comunidade, encontro, grupo, conversar",
        "en": "friends, community, meetup, group, chat",
        "es": "amigos, comunidad, encuentro, grupo, conversar",
    },
    "fun": {
        "pt-br": "diversão, jogo, passatempo, lazer, entretenimento",
        "en": "fun, game, hobby, leisure, entertainment",
        "es": "diversión, juego, pasatiempo, ocio, entretenimiento",
    },
}


def fill(apps: Any, schema_editor: Any) -> None:
    need_model = apps.get_model("catalog", "Need")
    for need in need_model.objects.filter(key__in=WORDS):
        if need.synonyms:
            continue
        need.synonyms = {
            language: [w.strip() for w in text.split(",") if w.strip()]
            for language, text in WORDS[need.key].items()
        }
        need.save(update_fields=["synonyms"])


class Migration(migrations.Migration):
    dependencies = [("catalog", "0006_explore")]
    operations = [migrations.RunPython(fill, migrations.RunPython.noop)]
