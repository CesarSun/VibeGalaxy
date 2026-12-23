"""Addresses without language: counting, leaving for a creation, site map, robots.txt."""

from django.urls import path

from apps.discovery import sitemaps, views

app_name = "discovery"

urlpatterns = [
    path("e/", views.beacon, name="beacon"),
    path("go/<slug:slug>/", views.go, name="go"),
    path("me/", views.state, name="state"),
    path("robots.txt", sitemaps.robots, name="robots"),
    path("sitemap.xml", sitemaps.index, name="sitemap_index"),
    path("sitemap-<str:section>.xml", sitemaps.section, name="sitemap"),
]
