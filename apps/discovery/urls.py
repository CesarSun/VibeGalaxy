"""Addresses without language: counting, leaving for a creation, site map, robots.txt."""

from django.urls import path

from apps.discovery import sitemaps, views

app_name = "discovery"

urlpatterns = [
    path("e/", views.beacon, name="beacon"),
    path("go/<slug:slug>/", views.go, name="go"),
    path("me/", views.state, name="state"),
    path("robots.txt", sitemaps.robots, name="robots"),
    # Browsers ask for /favicon.ico on their own (D-095); the pages point at the real files.
    path("favicon.ico", views.favicon, name="favicon"),
    path("sitemap.xml", sitemaps.index, name="sitemap_index"),
    path("sitemap-<str:section>.xml", sitemaps.section, name="sitemap"),
]
