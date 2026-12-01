from rest_framework.generics import CreateAPIView, ListAPIView
from rest_framework.permissions import IsAuthenticated
from .serializers import (
    TaskCreateSerializer,
    TaskListSerializer,
    TaskUpdateSerializer,
)
from task_app.models import Task
from rest_framework.generics import GenericAPIView
from rest_framework.mixins import UpdateModelMixin, DestroyModelMixin
from .permissions import IsTaskOwnerOrBoardOwner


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
