from allauth.account.decorators import secure_admin_login
from django.conf import settings
from django.conf.urls.i18n import i18n_patterns
from django.contrib import admin
from django.urls import include, path

from apps.core.views import root_redirect

# Admin sign-in goes through allauth, so the second factor (MFA) applies there too.
admin.site.login = secure_admin_login(admin.site.login)  # type: ignore[method-assign]

urlpatterns = [
    path("", root_redirect, name="root"),
    path("admin/", admin.site.urls),
]

# Public pages always carry the language prefix: /en/, /pt-br/, /es/ (docs/04-arquitetura.md §7).
urlpatterns += i18n_patterns(
    path("", include("apps.core.urls")),
    path("", include("apps.creators.urls")),
    path("accounts/", include("apps.identity.urls")),
    path("accounts/", include("allauth.urls")),
    path("manage/profiles/", include("apps.creators.backoffice_urls")),
    path("manage/", include("apps.identity.backoffice_urls")),
    prefix_default_language=True,
)

if settings.DEBUG:  # uploaded files from local storage (D-078); a CDN/bucket serves them in prod
    from django.conf.urls.static import static

    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
