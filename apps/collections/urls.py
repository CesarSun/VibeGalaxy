from django.urls import path

from apps.collections import views

app_name = "collections"

urlpatterns = [
    path("collections/", views.index, name="index"),
    path("collections/<slug:slug>/", views.page, name="page"),
    path("collections/<slug:slug>/follow/", views.follow, name="follow"),
    path("collections/<slug:slug>/edit/", views.edit, name="edit"),
    path("manage/collections/", views.manage, name="manage"),
    path("manage/collections/add/<slug:product_slug>/", views.add_to, name="add_to"),
]
