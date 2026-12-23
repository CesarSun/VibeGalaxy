from django.urls import path

from apps.creators import team_views, views

app_name = "creators"

urlpatterns = [
    path("creators/", views.directory, name="directory"),
    path("@<str:handle>/", views.profile, name="profile"),
    path("accounts/welcome/", views.welcome, name="welcome"),
    path("accounts/profile/", views.edit, name="edit"),
    path("accounts/profile/contest/", views.contest, name="contest"),
    path("accounts/profile/handle-check/", views.handle_check, name="handle_check"),
    path("accounts/profile/owner-state/", views.owner_state, name="owner_state"),
    path("accounts/profile/site/", team_views.site, name="site"),
    path("accounts/teams/new/", team_views.create, name="team_new"),
    path("accounts/teams/new/handle-check/", views.handle_check, {"pk": 0}, name="team_new_check"),
    path("accounts/teams/invites/<int:invite_id>/", team_views.answer, name="team_answer"),
    path("accounts/teams/<int:pk>/", team_views.team, name="team"),
    path("accounts/teams/<int:pk>/profile/", views.edit, name="team_edit"),
    path("accounts/teams/<int:pk>/profile/contest/", views.contest, name="team_contest"),
    path("accounts/teams/<int:pk>/profile/handle-check/", views.handle_check, name="team_handle_check"),
    path("accounts/teams/<int:pk>/profile/site/", team_views.site, name="team_site"),
    path("accounts/teams/<int:pk>/invite/", team_views.invite, name="team_invite"),
    path("accounts/teams/<int:pk>/invites/<int:invite_id>/", team_views.cancel_invite, name="team_cancel"),
    path("accounts/teams/<int:pk>/members/<int:membership_id>/", team_views.member, name="team_member"),
    path("accounts/teams/<int:pk>/leave/", team_views.leave, name="team_leave"),
    path("accounts/teams/<int:pk>/close/", team_views.close, name="team_close"),
]
