"""Database model for collaborative boards."""

from django.db import models
from django.conf import settings


class Board(models.Model):
    """A workspace owned by a user and shared with optional members."""

    title = models.CharField()
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="owned_boards"
    )
    members = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="boards")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """Return the board title for readable Django representations."""
        return self.title
