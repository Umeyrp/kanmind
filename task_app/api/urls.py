"""URL patterns for tasks, task filters, and nested comments."""

from django.urls import path
from .views import (
    TaskCreateView,
    TaskListView,
    TaskUpdateDeleteView,
    CommentListView,
    CommentDeleteView,
)

urlpatterns = [
    path("assigned-to-me/", TaskListView.as_view(), name="assigned-to-me"),
    path("reviewing/", TaskListView.as_view(), name="reviewing"),
    path("", TaskCreateView.as_view()),
    path("<int:pk>/", TaskUpdateDeleteView.as_view()),
    path("<int:task_pk>/comments/", CommentListView.as_view()),
    path("<int:task_pk>/comments/<int:pk>/", CommentDeleteView.as_view()),
]
