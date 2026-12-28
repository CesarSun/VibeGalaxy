from django.urls import path

from apps.messaging import views

app_name = "messaging"

urlpatterns = [
    path("@<str:handle>/contact/", views.contact, name="contact"),
    path("messages/spam/<str:token>/", views.spam, name="spam"),
    path("accounts/conversations/", views.conversations, name="conversations"),
    path("accounts/conversations/<int:pk>/", views.conversations, name="conversation"),
    path("accounts/conversations/<int:pk>/report/<int:message_id>/", views.report, name="report"),
]
