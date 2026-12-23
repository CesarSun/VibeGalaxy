from django.urls import path

from apps.discovery import backoffice

app_name = "insights"

urlpatterns = [
    path("searches/", backoffice.searches, name="searches"),
    path("beta/", backoffice.beta_numbers, name="beta"),
]
