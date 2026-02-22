from django.urls import path
from . import views

app_name = "community"

urlpatterns = [
    path("", views.post_list, name="post_list"),
    path("post/create/", views.create_post, name="create_post"),
    path("post/<int:pk>/", views.post_detail, name="post_detail"),
    path("post/<int:pk>/comment/", views.add_comment, name="add_comment"),
    path("post/<int:pk>/like/", views.like_post, name="like_post"),
]