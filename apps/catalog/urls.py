from django.urls import path

from apps.catalog import backoffice, explore_views, request_views, spot_views, views

app_name = "catalog"

urlpatterns = [
    path("", explore_views.explore_page, name="explore"),
    path("publish/", views.start, name="start"),
    path("products/<slug:slug>/", views.product, name="product"),
    path("products/<slug:slug>/request/", request_views.ask, name="ask"),
    path("products/<slug:slug>/share.jpg", views.share_image, name="share_image"),
    path("requests/<str:token>/", request_views.follow, name="request"),
    path("manage/categories/", backoffice.categories, name="categories"),
    path("manage/categories/<int:pk>/move/", backoffice.move, name="category_move"),
    path("manage/featured/", backoffice.featured, name="featured"),
    path("manage/top/", spot_views.board, name="spots"),
    path("manage/top/new/", spot_views.edit, name="spot_new"),
    path("manage/top/house/<int:house>/", spot_views.edit, name="spot_house"),
    path("manage/top/<int:pk>/", spot_views.edit, name="spot"),
    path("manage/top/<int:pk>/undo/", spot_views.undo, name="spot_undo"),
    path("manage/top/<int:pk>/delete/", spot_views.delete, name="spot_delete"),
    path("manage/creations/<int:pk>/fix/", request_views.fix, name="fix"),
    path("accounts/creations/", views.mine, name="mine"),
    path("accounts/creations/<int:pk>/", views.detail, name="detail"),
    path("accounts/creations/<int:pk>/draft/", views.draft, name="draft"),
    path("accounts/creations/<int:pk>/next/", views.next_step, name="next"),
    path("accounts/creations/<int:pk>/clear/", views.clear_import, name="clear_import"),
    path("accounts/creations/<int:pk>/proof/", views.proof, name="proof"),
    path("accounts/creations/<int:pk>/proof/github/", views.proof_github, name="proof_github"),
    path("accounts/creations/<int:pk>/preview/", views.preview, name="preview"),
    path("accounts/creations/<int:pk>/submit/", views.submit, name="submit"),
    path("accounts/creations/<int:pk>/withdraw/", views.withdraw, name="withdraw"),
    path("accounts/creations/<int:pk>/contest/", views.contest, name="contest"),
    path("accounts/creations/<int:pk>/money/", views.money, name="money"),
    path("accounts/creations/<int:pk>/delete/", views.delete, name="delete"),
]
