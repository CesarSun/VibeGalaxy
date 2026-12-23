from django.urls import path

from apps.engagement import views

app_name = "engagement"

urlpatterns = [
    path("products/<slug:slug>/save/", views.save, name="save"),
    path("products/<slug:slug>/recommend/", views.recommend, name="recommend"),
]
