from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from board_app.models import Board
from task_app.models import Task
from .serializers import (
    BoardListSerializer,
    BoardDetailSerializer,
    BoardUpdateSerializer,
)
from django.db.models import Count, Q
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework import status
from rest_framework.response import Response
from .permissions import IsOwnerOrMember


# Liste alle Boards wenn Eingeloggt und wenn User der Owner oder Member ist
class BoardListView(ListCreateAPIView):
    serializer_class = BoardListSerializer
    permission_classes = [IsAuthenticated]

    # GET erweitert das board um weitere felder und filtert nach owner oder member für eingeloggten user
    def get_queryset(self):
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

    # POST erweitert das board um weitere felder für den Response nachdem es gespeichert wird
    def create(self, request, *args, **kwargs):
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
    queryset = Board.objects.all()
    permission_classes = [IsAuthenticated, IsOwnerOrMember]

    def get_serializer_class(self):
        if self.request.method == "GET":
            return BoardDetailSerializer
        return BoardUpdateSerializer
