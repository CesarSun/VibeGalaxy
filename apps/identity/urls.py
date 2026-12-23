from django.urls import path

from apps.identity import views

app_name = "identity"

urlpatterns = [
    path("", views.account_home, name="account"),
    path("settings/", views.account_settings, name="settings"),
    path("export/", views.account_export, name="export"),
    path("delete/", views.account_delete, name="delete"),
    path("terms/", views.accept_terms, name="accept_terms"),
    path("feedback/", views.feedback, name="feedback"),
    path("request-invite/", views.request_invite, name="request_invite"),
]
