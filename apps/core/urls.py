from django.urls import path

from apps.core import views

app_name = "core"

urlpatterns = [
    path("design/", views.design_system, name="design"),
    path("terms/", views.legal_page, {"key": "terms"}, name="terms"),
    path("privacy/", views.legal_page, {"key": "privacy"}, name="privacy"),
    path("rules/", views.legal_page, {"key": "rules"}, name="rules"),
    path("copyright/", views.legal_page, {"key": "copyright"}, name="copyright"),
    path("how-it-works/", views.legal_page, {"key": "about"}, name="about"),
]
