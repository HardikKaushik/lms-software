"""
User models for the CRM system
"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class Role(models.TextChoices):
    """User roles in the system"""
    SUPER_ADMIN = 'super_admin', 'Super Admin'
    ADMIN = 'admin', 'Admin'
    SALES_AGENT = 'sales_agent', 'Sales Agent'
    SUPPORT_AGENT = 'support_agent', 'Support Agent'


class User(AbstractUser):
    """
    Custom User model with role-based access control
    """
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.SALES_AGENT,
        db_index=True
    )
    phone = models.CharField(max_length=20, blank=True, null=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_login = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'users'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['role']),
            models.Index(fields=['email']),
        ]
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    @property
    def is_super_admin(self):
        return self.role == Role.SUPER_ADMIN
    
    @property
    def is_admin(self):
        return self.role in [Role.SUPER_ADMIN, Role.ADMIN]
    
    @property
    def is_sales_agent(self):
        return self.role == Role.SALES_AGENT
    
    @property
    def is_support_agent(self):
        return self.role == Role.SUPPORT_AGENT


class UserActivity(models.Model):
    """
    Audit log for user activities
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    action = models.CharField(max_length=100)
    resource_type = models.CharField(max_length=50, blank=True)
    resource_id = models.IntegerField(null=True, blank=True)
    details = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'user_activities'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['resource_type', 'resource_id']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.action} at {self.created_at}"
