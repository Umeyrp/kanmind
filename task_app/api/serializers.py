"""Serializers for tasks, task assignment, and comments."""

from rest_framework import serializers
from django.contrib.auth import get_user_model
from board_app.api.serializers import UserShortSerializer
from task_app.models import Task, Comment
from board_app.models import Board
from rest_framework.exceptions import PermissionDenied, NotFound

User = get_user_model()


class TaskSerializer(serializers.ModelSerializer):
    """Provide the common read representation shared by task endpoints."""

    assignee = UserShortSerializer(read_only=True)
    reviewer = UserShortSerializer(read_only=True)
    comments_count = serializers.SerializerMethodField()

    def get_comments_count(self, obj):
        """Return the number of comments associated with a task."""
        return obj.comments.count()

    class Meta:
        model = Task
        fields = [
            "id",
            "title",
            "description",
            "status",
            "priority",
            "assignee",
            "reviewer",
            "due_date",
            "comments_count",
        ]


class BoardField(serializers.PrimaryKeyRelatedField):
    def to_internal_value(self, data):
        try:
            return super().to_internal_value(data)
        except serializers.ValidationError:
            raise NotFound("Board not found.")


class TaskCreateSerializer(TaskSerializer):
    """Validate task creation against the selected board's membership."""

    board = BoardField(queryset=Board.objects.all())
    assignee_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        source="assignee",
        write_only=True,
        required=False,
        allow_null=True,
    )
    reviewer_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        source="reviewer",
        write_only=True,
        required=False,
        allow_null=True,
    )

    def validate(self, data):
        """Ensure selected assignees and reviewers have board access."""
        board = data.get("board")
        user = self.context["request"].user

        if not (self.is_board_member_or_owner(board, user)):
            raise PermissionDenied("Permission denied")

        for field in ("assignee", "reviewer"):
            person = data.get(field)
            if person and not (self.is_board_member_or_owner(board, person)):
                raise PermissionDenied(
                    f"{field.capitalize()} must be a member or owner"
                )

        return data

    def is_board_member_or_owner(self, board, user):
        """Return whether a user owns or is a member of a board."""
        return board.owner == user or board.members.filter(id=user.id).exists()

    class Meta(TaskSerializer.Meta):
        fields = [
            "id",
            "board",
            "title",
            "description",
            "status",
            "priority",
            "assignee",
            "reviewer",
            "assignee_id",
            "reviewer_id",
            "due_date",
            "comments_count",
        ]


class TaskListSerializer(TaskSerializer):
    """Include the board identifier when serializing task list entries."""

    board = serializers.PrimaryKeyRelatedField(queryset=Board.objects.all())

    class Meta(TaskSerializer.Meta):
        model = Task
        fields = [
            "id",
            "board",
            "title",
            "description",
            "status",
            "priority",
            "assignee",
            "reviewer",
            "due_date",
            "comments_count",
        ]


class TaskUpdateSerializer(TaskSerializer):
    """Validate permitted assignee and reviewer changes on an existing task."""

    assignee_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        source="assignee",
        write_only=True,
        required=False,
        allow_null=True,
    )
    reviewer_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        source="reviewer",
        write_only=True,
        required=False,
        allow_null=True,
    )

    def validate(self, data):
        """Require selected assignees and reviewers to belong to the board."""
        board = self.instance.board

        for field in ("assignee", "reviewer"):
            person = data.get(field)
            if person and not (self.is_board_member_or_owner(board, person)):
                raise PermissionDenied(
                    f"{field.capitalize()} must be a member or owner"
                )

        return data

    def is_board_member_or_owner(self, board, user):
        """Return whether a user owns or is a member of a board."""
        return board.owner == user or board.members.filter(id=user.id).exists()

    class Meta(TaskSerializer.Meta):
        model = Task
        fields = [
            "id",
            "title",
            "description",
            "status",
            "priority",
            "assignee_id",
            "reviewer_id",
            "assignee",
            "reviewer",
            "due_date",
        ]


class CommentSerializer(serializers.ModelSerializer):
    """Serialize comment content, author name, and creation timestamp."""

    author = serializers.CharField(source="author.fullname", read_only=True)

    class Meta:
        model = Comment
        fields = ["id", "created_at", "author", "content"]
