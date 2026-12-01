"""HTTP endpoints for listing, creating, and maintaining boards."""

from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from board_app.models import Board
from .serializers import (
    BoardListSerializer,
    BoardDetailSerializer,
    BoardUpdateSerializer,
)
from django.db.models import Count, Q
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from rest_framework.response import Response
from .permissions import IsOwnerOrMember


class BoardListView(ListCreateAPIView):
    """List accessible boards or create a board owned by the current user."""

    serializer_class = BoardListSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Return boards the current user owns or belongs to with statistics."""
        user = self.request.user

        return (
            Board.objects.filter(Q(owner=user) | Q(members=user))
            .annotate(
                member_count=Count("members", distinct=True),
                ticket_count=Count("tasks", distinct=True),
                tasks_to_do_count=Count(
                    "tasks", filter=Q(tasks__status="to-do"), distinct=True
                ),
                tasks_high_prio_count=Count(
                    "tasks", filter=Q(tasks__priority="high"), distinct=True
                ),
            )
            .distinct()
        )

    def create(self, request, *args, **kwargs):
        """Create a board and return it with its computed list statistics."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        board = serializer.save(owner=request.user)

        board = Board.objects.annotate(
            member_count=Count("members", distinct=True),
            ticket_count=Count("tasks", distinct=True),
            tasks_to_do_count=Count(
                "tasks", filter=Q(tasks__status="to-do"), distinct=True
            ),
            tasks_high_prio_count=Count(
                "tasks", filter=Q(tasks__priority="high"), distinct=True
            ),
        ).get(pk=board.pk)

        output_serializer = self.get_serializer(board)
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)


class BoardDetailView(RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete one board subject to membership rules."""

    queryset = Board.objects.all()
    permission_classes = [IsAuthenticated, IsOwnerOrMember]

    def get_serializer_class(self):
        """Select the detailed read serializer or the write serializer by method."""
        if self.request.method == "GET":
            return BoardDetailSerializer
        return BoardUpdateSerializer
