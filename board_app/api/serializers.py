"""Serializers that shape board list, detail, and update responses."""

from rest_framework import serializers
from board_app.models import Board
from auth_app.api.serializers import UserShortSerializer
from task_app.api.serializers import TaskSerializer
from django.conf import settings
from django.contrib.auth import get_user_model

User = get_user_model()


class BoardListSerializer(serializers.ModelSerializer):
    """Serialize boards with aggregate counters for the board list endpoint."""
    member_count = serializers.IntegerField(read_only=True)
    ticket_count = serializers.IntegerField(read_only=True)
    tasks_to_do_count = serializers.IntegerField(read_only=True)
    tasks_high_prio_count = serializers.IntegerField(read_only=True)
    owner_id = serializers.IntegerField(source="owner.pk", read_only=True)
    members = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), many=True, write_only=True
    )

    class Meta:
        model = Board
        fields = [
            "id",
            "title",
            "members",
            "member_count",
            "ticket_count",
            "tasks_to_do_count",
            "tasks_high_prio_count",
            "owner_id",
        ]


class BoardDetailSerializer(serializers.ModelSerializer):
    """Serialize a board with its members and tasks for the detail endpoint."""
    owner_id = serializers.IntegerField(source="owner.pk", read_only=True)
    members = UserShortSerializer(many=True, read_only=True)
    tasks = TaskSerializer(many=True, read_only=True)

    class Meta:
        model = Board
        fields = [
            "id",
            "title",
            "owner_id",
            "members",
            "tasks",
        ]


class BoardUpdateSerializer(serializers.ModelSerializer):
    """Accept board title and membership updates while exposing user details."""
    owner_data = UserShortSerializer(source="owner", read_only=True)
    members_data = UserShortSerializer(source="members", many=True, read_only=True)
    members = serializers.PrimaryKeyRelatedField(
        many=True, queryset=User.objects.all(), required=False, write_only=True
    )

    class Meta:
        model = Board
        fields = [
            "id",
            "title",
            "owner_data",
            "members_data",
            "members",
        ]
        read_only_fields = ["id", "owner_data", "members_data"]
