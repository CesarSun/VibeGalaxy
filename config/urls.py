from django.conf.urls.i18n import i18n_patterns
from django.contrib import admin
from django.urls import include, path

from apps.core.views import root_redirect

urlpatterns = [
    path("", root_redirect, name="root"),
    path("admin/", admin.site.urls),
]

# Public pages always carry the language prefix: /en/, /pt-br/, /es/ (docs/04-arquitetura.md §7).
urlpatterns += i18n_patterns(
    path("", include("apps.core.urls")),
    prefix_default_language=True,
)
