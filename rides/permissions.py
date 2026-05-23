from rest_framework.permissions import BasePermission


class IsAdminRole(BasePermission):
    message = 'Only users with the admin role may access this API.'

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and getattr(request.user, 'is_admin', False)
        )
