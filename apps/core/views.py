from __future__ import annotations

from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.http import HttpRequest, HttpResponse, HttpResponseBase, HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse
from django.utils import translation
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

from apps.core import backoffice, design_demo, legal
from apps.core.http import public_page

_PUBLIC_CODES = {code for code, _name in settings.PUBLIC_LANGUAGES}


@never_cache
def root_redirect(request: HttpRequest) -> HttpResponseBase:
    """`/` -> `/<language>/` from the language cookie or Accept-Language. Never cached."""
    language = translation.get_language_from_request(request)
    if language not in _PUBLIC_CODES:
        language = settings.LANGUAGE_CODE
    with translation.override(language):
        return HttpResponseRedirect(reverse("catalog:explore"))


@public_page
@require_GET
def legal_page(request: HttpRequest, key: str) -> HttpResponse:
    """Terms, privacy, rules, copyright and how it works (E-F4.7, D-091): summary, index, full text."""
    document = legal.read(key, translation.get_language() or settings.LANGUAGE_CODE)
    context = {"document": document, "versioned": key in legal.VERSIONED}
    return render(request, "core/legal.html", context)


DESIGN_TABS = [
    ("explorar", "Explorar"),
    ("colecoes", "Coleções"),
    ("criadores", "Criadores"),
    ("perfil", "Perfil"),
]


@never_cache
def design_system(request: HttpRequest) -> HttpResponse:
    """Living reference of the design system (E-F3.4). Outside prod, or for the team."""
    if settings.ENV == "prod" and not backoffice.can(request.user, "backoffice"):
        raise PermissionDenied
    import json

    version = json.loads(
        (settings.BASE_DIR / "design" / "tokens" / "tokens.json").read_text(encoding="utf-8")
    )
    tab = request.GET.get("tab", "explorar")
    if tab not in dict(DESIGN_TABS):
        tab = "explorar"
    return render(
        request,
        "core/design.html",
        {
            "tab": tab,
            "tabs": DESIGN_TABS,
            "version": version["meta"]["version"],
            "formats": ["Tudo", "Apps", "Planilhas e arquivos", "Jogos", "Livros"],
            "people": ["Ana Lima", "Bruno Reis", "Carla Souza", "Diego Alves", "Eva Nunes"],
            "nav": "explorar",
            "demo": design_demo.demo(),
        },
    )
