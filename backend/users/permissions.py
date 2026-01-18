"""
Custom permissions for users app
"""
from rest_framework import permissions


class IsAdminOrSelf(permissions.BasePermission):
    """
    Permission to allow admins or the user themselves to access
    """
    def has_object_permission(self, request, view, obj):
        # Admins can access any user
        if request.user.is_staff or request.user.is_admin:
            return True
        # Users can only access their own data
        return obj == request.user

