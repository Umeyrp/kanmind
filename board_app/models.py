from django.db import models
from django.conf import settings

# Create your models here.


class Board(models.Model):
    title = models.CharField()
    owner_id = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="owned_boards"
    )
    members = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="boards")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
