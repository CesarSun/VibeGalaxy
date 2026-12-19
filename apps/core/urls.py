from django.urls import path

from apps.core import views

app_name = "core"

urlpatterns = [
    path("", views.hello, name="hello"),
    path("design/", views.design_system, name="design"),
]
