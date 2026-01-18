"""
Custom permissions for leads app
"""
from rest_framework import permissions


class LeadPermission(permissions.BasePermission):
    """
    Permission to allow users to access leads based on their role
    """
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return True
    
    def has_object_permission(self, request, view, obj):
        # Admins can access any lead
        if request.user.is_admin or request.user.is_super_admin:
            return True
        
        # Agents can access assigned leads OR unassigned leads
        if obj.assigned_to == request.user or obj.assigned_to is None:
            return True
        
        return False

