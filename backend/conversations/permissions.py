"""
Custom permissions for conversations app
"""
from rest_framework import permissions


class ConversationPermission(permissions.BasePermission):
    """
    Permission to allow users to access conversations based on their role
    """
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return True
    
    def has_object_permission(self, request, view, obj):
        # Admins can access any conversation
        if request.user.is_admin or request.user.is_super_admin:
            return True
        
        # Agents can only access assigned conversations
        if obj.assigned_to == request.user:
            return True
        
        return False

