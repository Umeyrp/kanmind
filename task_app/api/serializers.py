from rest_framework import serializers
from django.contrib.auth import get_user_model
from board_app.api.serializers import UserShortSerializer
from task_app.models import Task
from board_app.models import Board
from rest_framework.exceptions import PermissionDenied

User = get_user_model()


class TaskSerializer(serializers.ModelSerializer):
    assignee = UserShortSerializer(read_only=True)
    reviewer = UserShortSerializer(read_only=True)
    comments_count = serializers.SerializerMethodField()

    def get_comments_count(self, obj):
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


class TaskCreateSerializer(TaskSerializer):
    board = serializers.PrimaryKeyRelatedField(queryset=Board.objects.all())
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
        board = data.get("board")
        user = self.context["request"].user

        if not (self.is_board_member_or_owner(board, user)):
            raise PermissionDenied({"Error": "Permission denied"})

        for field in ("assignee", "reviewer"):
            person = data.get(field)
            if person and not (self.is_board_member_or_owner(board, person)):
                raise PermissionDenied(
                    {"Error": f"{field.capitalize()} must be a member or owner"}
                )

        return data

    def is_board_member_or_owner(self, board, user):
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
        board = data.get("board")
        assignee_id = data.get("assignee_id")
        reviewer_id = data.get("reviewer_id")

        is_member_of_board = (
            board.members.filter(id=assignee_id)
            or board.members.filter(id=reviewer_id).exists()
        )
        if not (is_member_of_board):
            raise PermissionDenied({"Error": "Permission denied!!!!!!"})

        return

    def validate(self, data):
        board = self.instance.board

        for field in ("assignee", "reviewer"):
            person = data.get(field)
            if person and not (self.is_board_member_or_owner(board, person)):
                raise PermissionDenied(
                    {"Error": f"{field.capitalize()} must be a member or owner"}
                )

        return data

    def is_board_member_or_owner(self, board, user):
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
