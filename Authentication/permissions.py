from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdminOrTeacherOrReadOnly(BasePermission):
    """
    Admin & Teacher: Full access (GET, POST, PUT, PATCH, DELETE)
    Student: Read-only access (GET, AI Report)
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        return request.user.role in ['admin', 'teacher'] or request.user.is_superuser