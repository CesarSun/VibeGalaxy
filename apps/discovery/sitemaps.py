"""Site map and robots.txt (E-F4.5 part 2; docs/04-arquitetura.md §9).

In the closed beta the site is not indexed (D-066): robots.txt asks search engines to stay out
and the site map does not exist. Both switch on with `SITE_INDEXABLE` at the public opening.
The map lists each page in every public language, with hreflang alternates and the real date
of the last change.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from django.conf import settings
from django.contrib.sitemaps import Sitemap
from django.contrib.sitemaps import views as sitemap_views
from django.http import Http404, HttpRequest, HttpResponse, HttpResponseBase
from django.urls import reverse
from django.views.decorators.http import require_GET

from apps.catalog import services as catalog
from apps.creators import services as creators

if TYPE_CHECKING:  # generic in the type stubs only
    Base = Sitemap[Any]
else:
    Base = Sitemap

LANGUAGES = [code for code, _name in settings.PUBLIC_LANGUAGES]


class _Localized(Base):
    i18n = True
    alternates = True
    x_default = True
    languages = LANGUAGES


class Creations(_Localized):
    def items(self) -> Any:
        return catalog.public().only("slug", "updated_at").order_by("pk")

    def location(self, item: Any) -> str:
        return reverse("catalog:product", args=[item.slug])

    def lastmod(self, item: Any) -> Any:
        return item.updated_at


class People(_Localized):
    """Only profiles with creations on the site (the others are not indexed, D-079)."""

    def items(self) -> Any:
        with_works = catalog.public().values("creator_id")
        return creators.visible().filter(pk__in=with_works).only("handle", "updated_at").order_by("pk")

    def location(self, item: Any) -> str:
        return reverse("creators:profile", args=[item.handle])

    def lastmod(self, item: Any) -> Any:
        return item.updated_at


class Pages(_Localized):
    def items(self) -> list[str]:
        return ["catalog:explore", "creators:directory"]

    def location(self, item: str) -> str:
        return reverse(item)


SECTIONS: dict[str, type[Base]] = {"creations": Creations, "people": People, "pages": Pages}


@require_GET
def index(request: HttpRequest) -> HttpResponseBase:
    if not settings.SITE_INDEXABLE:
        raise Http404
    return sitemap_views.index(request, SECTIONS, sitemap_url_name="discovery:sitemap")


@require_GET
def section(request: HttpRequest, section: str) -> HttpResponseBase:
    if not settings.SITE_INDEXABLE:
        raise Http404
    return sitemap_views.sitemap(request, SECTIONS, section=section)


@require_GET
def robots(request: HttpRequest) -> HttpResponse:
    if not settings.SITE_INDEXABLE:
        lines = ["User-agent: *", "Disallow: /"]
    else:
        private = ["/admin/", "/go/", "/e/", *(f"/{code}/accounts/" for code in LANGUAGES)]
        private += [f"/{code}/manage/" for code in LANGUAGES]
        lines = ["User-agent: *", *(f"Disallow: {path}" for path in private), "Allow: /"]
        lines.append(f"Sitemap: {request.build_absolute_uri(reverse('discovery:sitemap_index'))}")
    response = HttpResponse("\n".join(lines) + "\n", content_type="text/plain; charset=utf-8")
    response["Cache-Control"] = "public, max-age=3600"
    return response
