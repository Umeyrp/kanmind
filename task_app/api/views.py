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
    serializer_class = TaskCreateSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class TaskListView(ListAPIView):
    serializer_class = TaskListSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        url_name = self.request.resolver_match.url_name
        user = self.request.user
        if url_name == "assigned-to-me":
            return Task.objects.filter(assignee=user)
        elif url_name == "reviewing":
            return Task.objects.filter(reviewer=user)


class TaskUpdateDeleteView(UpdateModelMixin, DestroyModelMixin, GenericAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskUpdateSerializer
    permission_classes = [IsAuthenticated, IsTaskOwnerOrBoardOwner]

    def patch(self, request, *args, **kwargs):
        return self.partial_update(request, *args, **kwargs)

    def delete(self, request, *args, **kwargs):
        return self.destroy(request, *args, **kwargs)


class CommentListView(ListCreateAPIView):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrMember]

    def get_queryset(self):
        return Comment.objects.filter(task_id=self.kwargs["task_pk"]).order_by(
            "created_at"
        )

    def perform_create(self, serializer):
        task = get_object_or_404(Task, pk=self.kwargs["task_pk"])
        serializer.save(author=self.request.user, task=task)


class CommentDeleteView(DestroyAPIView):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrMember, IsCommentOwner]

    def get_queryset(self):
        return Comment.objects.filter(
            task_id=self.kwargs["task_pk"], pk=self.kwargs["pk"]
        )
