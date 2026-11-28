from rest_framework.generics import ListCreateAPIView
from board_app.models import Board
from .serializers import BoardListSerializer
from rest_framework.permissions import AllowAny, IsAuthenticated


class BoardListView(ListCreateAPIView):
    queryset = Board.objects.all()
    serializer_class = BoardListSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(owner_id=self.request.user)
        return
