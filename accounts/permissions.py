from rest_framework.permissions import BasePermission


class IsResident(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role == "resident"
        )


class IsStaffUser(BasePermission):
    """App role staff — Django is_staff se alag."""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role == "staff"
        )


class IsAdminRole(BasePermission):
    """App role admin."""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role == "admin"
        )


class IsStaffOrAdmin(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role in ("staff", "admin")
        )