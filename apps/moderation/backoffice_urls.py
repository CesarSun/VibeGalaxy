from django.urls import path

from apps.moderation import backoffice

app_name = "moderation"

urlpatterns = [
    path("", backoffice.queue, name="queue"),
    path("<int:pk>/decide/", backoffice.decide, name="decide"),
    path("blocklist/", backoffice.blocklist, name="blocklist"),
    path("blocklist/<int:pk>/remove/", backoffice.unblock, name="unblock"),
]
