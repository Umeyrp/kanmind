"""Django admin registration for tasks and comments."""

from django.contrib import admin
from .models import Task, Comment


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    """Configure task columns displayed in the admin list view."""

    list_display = (
        "id",
        "title",
        "description",
        "status",
        "priority",
        "board",
        "assignee",
        "reviewer",
        "owner",
    )


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """Configure comment columns displayed in the admin list view."""

    list_display = ("id", "content", "author", "task", "created_at")
