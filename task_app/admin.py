from django.contrib import admin
from .models import Task, Comment


# Register your models here.
@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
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
    list_display = ("id", "content", "author", "task", "created_at")
