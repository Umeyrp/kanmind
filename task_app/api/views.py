"""HTTP endpoints for creating, filtering, updating, and commenting on tasks."""

from rest_framework.generics import (
    CreateAPIView,
    ListAPIView,
    ListCreateAPIView,
    DestroyAPIView,
)
from rest_framework.permissions import IsAuthenticated
from .serializers import (
    TaskCreateSerializer,
    TaskListSerializer,
    TaskUpdateSerializer,
    CommentSerializer,
)
from task_app.models import Task, Comment
from rest_framework.generics import GenericAPIView
from rest_framework.mixins import UpdateModelMixin, DestroyModelMixin
from .permissions import IsTaskOwnerOrBoardOwner, IsOwnerOrMember, IsCommentOwner
from django.shortcuts import get_object_or_404


class TaskCreateView(CreateAPIView):
    """Create a task and assign its owner to the authenticated user."""

    serializer_class = TaskCreateSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        """Persist the task with the requester as its owner."""
        serializer.save(owner=self.request.user)


class TaskListView(ListAPIView):
    """List tasks assigned to or reviewed by the authenticated user."""

    serializer_class = TaskListSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Choose the task relation to filter from the resolved URL name."""
        url_name = self.request.resolver_match.url_name
        user = self.request.user
        if url_name == "assigned-to-me":
            return Task.objects.filter(assignee=user)
        elif url_name == "reviewing":
            return Task.objects.filter(reviewer=user)


class TaskUpdateDeleteView(UpdateModelMixin, DestroyModelMixin, GenericAPIView):
    """Partially update or delete a task when the requester has access."""

    queryset = Task.objects.all()
    serializer_class = TaskUpdateSerializer
    permission_classes = [IsAuthenticated, IsTaskOwnerOrBoardOwner]

    def patch(self, request, *args, **kwargs):
        """Apply a partial update to the requested task."""
        return self.partial_update(request, *args, **kwargs)

    def delete(self, request, *args, **kwargs):
        """Delete the requested task when permission checks pass."""
        return self.destroy(request, *args, **kwargs)


class CommentListView(ListCreateAPIView):
    """List task comments or create a comment for a task board member."""

    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrMember]

    def get_queryset(self):
        """Return comments for the URL task ordered from oldest to newest."""
        return Comment.objects.filter(task_id=self.kwargs["task_pk"]).order_by(
            "created_at"
        )

    def perform_create(self, serializer):
        """Persist a comment using the current user and URL task as relations."""
        task = get_object_or_404(Task, pk=self.kwargs["task_pk"])
        serializer.save(author=self.request.user, task=task)


class CommentDeleteView(DestroyAPIView):
    """Delete a comment when the requester is its author and has board access."""

    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrMember, IsCommentOwner]

    def get_queryset(self):
        """Limit deletion to the comment identified within the URL task."""
        return Comment.objects.filter(
            task_id=self.kwargs["task_pk"], pk=self.kwargs["pk"]
        )
