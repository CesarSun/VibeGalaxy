from django.urls import path

from apps.creators import backoffice

app_name = "creators_backoffice"

urlpatterns = [
    path("", backoffice.profiles, name="profiles"),
    path("<int:pk>/classification/", backoffice.classification, name="classification"),
]
