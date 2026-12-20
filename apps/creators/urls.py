from django.urls import path

from apps.creators import views

app_name = "creators"

urlpatterns = [
    path("creators/", views.directory, name="directory"),
    path("@<str:handle>/", views.profile, name="profile"),
    path("accounts/welcome/", views.welcome, name="welcome"),
    path("accounts/profile/", views.edit, name="edit"),
    path("accounts/profile/contest/", views.contest, name="contest"),
    path("accounts/profile/handle-check/", views.handle_check, name="handle_check"),
    path("accounts/profile/owner-state/", views.owner_state, name="owner_state"),
]
