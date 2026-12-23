from django.urls import path

from apps.identity import backoffice_views as views

app_name = "backoffice"

urlpatterns = [
    path("", views.overview, name="overview"),
    path("invites/", views.invites, name="invites"),
    path("invites/<int:pk>/cancel/", views.invite_cancel, name="invite_cancel"),
    path("invites/<int:pk>/email/", views.invite_email, name="invite_email"),
    path("invites/requests/", views.invite_requests, name="invite_requests"),
    path("invites/requests/<int:pk>/", views.invite_request_decide, name="invite_request_decide"),
    path("accounts/", views.accounts, name="accounts"),
    path("feedback/", views.feedback_inbox, name="feedback"),
    path("feedback/<int:pk>/", views.feedback_mark, name="feedback_mark"),
    path("accounts/<int:pk>/", views.accounts, name="account"),
    path("accounts/<int:pk>/level/", views.account_level, name="account_level"),
    path("accounts/<int:pk>/suspend/", views.account_suspend, name="account_suspend"),
    path("accounts/<int:pk>/reactivate/", views.account_reactivate, name="account_reactivate"),
    path("accounts/<int:pk>/sessions/", views.account_sessions, name="account_sessions"),
    path("accounts/<int:pk>/delete/", views.account_delete, name="account_delete"),
    path("team/", views.team, name="team"),
    path("switches/", views.feature_flags, name="flags"),
    path("team/add/", views.team_add, name="team_add"),
    path("team/<int:pk>/remove/<str:role>/", views.team_remove, name="team_remove"),
    path("activity/", views.audit_log, name="audit"),
]
