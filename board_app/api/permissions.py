"""Object-level permissions for board access and deletion."""

from rest_framework.permissions import BasePermission


class IsOwnerOrMember(BasePermission):
    """Allow board members to access a board and owners to delete it."""

    def has_object_permission(self, request, view, obj):
        """Check membership for reads and updates, or ownership for deletion."""
        if request.method == "DELETE":
            return obj.owner == request.user
        return (
            obj.owner == request.user or obj.members.filter(id=request.user.id).exists()
        )
