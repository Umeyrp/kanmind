"""Django admin registration for boards."""

from django.contrib import admin
from .models import Board


@admin.register(Board)
class BoardAdmin(admin.ModelAdmin):
    """Configure the board columns displayed in the admin list view."""

    list_display = ("id", "title", "owner", "created_at")
