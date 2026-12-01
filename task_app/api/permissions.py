"""Permission classes that protect task and comment operations."""

from rest_framework.permissions import BasePermission
from django.shortcuts import get_object_or_404
from task_app.models import Task


class IsOwnerOrMember(BasePermission):
    """Allow comment access only to members of the comment task's board."""

    def has_permission(self, request, view):
        """Check board membership before resolving a task's comment collection."""
        task = get_object_or_404(Task, pk=view.kwargs["task_pk"])
        board = task.board
        return (
            board.owner == request.user
            or board.members.filter(id=request.user.id).exists()
        )

    def has_object_permission(self, request, view, obj):
        """Check board membership for a specific comment object."""
        board = obj.task.board
        return (
            board.owner == request.user
            or board.members.filter(id=request.user.id).exists()
        )


class IsTaskOwnerOrBoardOwner(BasePermission):
    """Control task updates for members and deletion for task or board owners."""

    def has_object_permission(self, request, view, obj):
        """Authorize the requested operation against a task's board relation."""
        if request.method == "DELETE":
            return obj.owner == request.user or obj.board.owner == request.user
        return (
            obj.board.members.filter(id=request.user.id).exists()
            or obj.board.owner == request.user
        )


class IsCommentOwner(BasePermission):
    """Allow destructive comment operations only to the comment author."""

    def has_object_permission(self, request, view, obj):
        """Return whether the requesting user authored the comment."""
        return obj.author == request.user
