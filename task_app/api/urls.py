from django.urls import path
from .views import TaskCreateView, TaskListView, TaskUpdateDeleteView

urlpatterns = [
    path("assigned-to-me/", TaskListView.as_view(), name="assigned-to-me"),
    path("reviewing/", TaskListView.as_view(), name="reviewing"),
    path("", TaskCreateView.as_view()),
    path("<int:pk>/", TaskUpdateDeleteView.as_view()),
    # path("<int:task_id/comments/"),
    # path("<int:task_id/comments/<int:comment_id>/"),
]
