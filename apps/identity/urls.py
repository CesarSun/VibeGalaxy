from django.urls import path

from apps.identity import views

app_name = "identity"

urlpatterns = [
    path("", views.account_home, name="account"),
    path("export/", views.account_export, name="export"),
    path("delete/", views.account_delete, name="delete"),
]
