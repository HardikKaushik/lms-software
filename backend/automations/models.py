"""
Automation models for the CRM system
"""
from django.db import models
from users.models import User


class AutomationRule(models.Model):
    """
    Automation rules for lead assignment and status updates
    """
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    # Rule Conditions (stored as JSON for flexibility)
    conditions = models.JSONField(default=dict)
    
    # Actions
    auto_assign_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='automation_rules'
    )
    auto_update_status = models.CharField(max_length=50, blank=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_automations')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'automation_rules'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name
