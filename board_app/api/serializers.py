from rest_framework import serializers
from board_app.models import Board
from django.conf import settings
from django.contrib.auth import get_user_model

User = get_user_model()


class BoardListSerializer(serializers.ModelSerializer):
    owner_id = serializers.IntegerField(source="owner_id.pk", read_only=True)
    members = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), many=True, write_only=True
    )

    class Meta:
        model = Board
        fields = ["id", "title", "owner_id", "members"]
