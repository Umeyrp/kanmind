from rest_framework.permissions import BasePermission


class IsOwnerOrMember(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method == "DELETE":
            return obj.owner == request.user
        return (
            obj.owner == request.user or obj.members.filter(id=request.user.id).exists()
        )


class IsTaskOwnerOrBoardOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method == "DELETE":
            return obj.owner == request.user or obj.board.owner == request.user
        return (
            obj.board.members.filter(id=request.user.id).exists()
            or obj.board.owner == request.user
        )
