from django.urls import path
from .views import TaskCreate

urlpatterns = [
    # path("assigned-to-me/"),
    # path("reviewing/"),
    path("", TaskCreate.as_view()),
    # path("<int:task_id"),
    # path("<int:task_id/comments/"),
    # path("<int:task_id/comments/<int:comment_id>/"),
]
