"""Head tags for public pages: robots, canonical, hreflang, language links (docs/04-arquitetura.md §9)."""

from __future__ import annotations

from dataclasses import dataclass

from django import template
from django.conf import settings
from django.http import HttpRequest
from django.template.context import Context
from django.urls import translate_url
from django.utils.html import format_html, format_html_join
from django.utils.safestring import SafeString
from django.utils.translation import get_language

register = template.Library()


@register.filter
def bcp47(code: str) -> str:
    """Django language code -> BCP 47 tag (pt-br -> pt-BR)."""
    first, *rest = code.split("-")
    return "-".join([first.lower(), *(part.upper() if len(part) == 2 else part for part in rest)])


def _request(context: Context) -> HttpRequest:
    request = context.get("request")
    if not isinstance(request, HttpRequest):
        raise template.TemplateSyntaxError("seo tags need the request context processor")
    return request


@register.simple_tag
def robots_meta() -> SafeString:
    """Beta runs with the site visible but not indexed (D-066)."""
    if settings.SITE_INDEXABLE:
        return SafeString("")
    return format_html('<meta name="robots" content="{}">', "noindex, nofollow")


@register.simple_tag(takes_context=True)
def alternate_links(context: Context) -> SafeString:
    """Canonical plus reciprocal hreflang links among the public languages and x-default."""
    url = _request(context).build_absolute_uri(_request(context).path)
    alternates = [(bcp47(code), translate_url(url, code)) for code, _name in settings.PUBLIC_LANGUAGES]
    alternates.append(("x-default", translate_url(url, settings.LANGUAGE_CODE)))
    canonical = format_html('<link rel="canonical" href="{}">', url)
    links = format_html_join("\n", '<link rel="alternate" hreflang="{}" href="{}">', alternates)
    return format_html("{}\n{}", canonical, links)


@dataclass(frozen=True)
class LanguageLink:
    code: str
    tag: str
    name: str
    url: str
    current: bool


@register.simple_tag(takes_context=True)
def language_links(context: Context) -> list[LanguageLink]:
    """Plain links to this page in each public language (no form, no cookie, no CSRF)."""
    path = _request(context).path
    current = get_language()
    return [
        LanguageLink(code, bcp47(code), name, translate_url(path, code), code == current)
        for code, name in settings.PUBLIC_LANGUAGES
    ]
