from rest_framework.permissions import BasePermission
from django.shortcuts import get_object_or_404
from task_app.models import Task


class IsOwnerOrMember(BasePermission):
    def has_permission(self, request, view):
        task = get_object_or_404(Task, pk=view.kwargs["task_pk"])
        board = task.board
        return (
            board.owner == request.user
            or board.members.filter(id=request.user.id).exists()
        )

    def has_object_permission(self, request, view, obj):
        board = obj.task.board
        return (
            board.owner == request.user
            or board.members.filter(id=request.user.id).exists()
        )


class IsTaskOwnerOrBoardOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method == "DELETE":
            return obj.owner == request.user or obj.board.owner == request.user
        return (
            obj.board.members.filter(id=request.user.id).exists()
            or obj.board.owner == request.user
        )


class IsCommentOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.author == request.user
