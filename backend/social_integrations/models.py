"""
Social media integration models
"""
from django.db import models
from django.utils import timezone
from users.models import User


class IntegrationPlatform(models.TextChoices):
    """Integration platforms"""
    FACEBOOK = 'facebook', 'Facebook'
    INSTAGRAM = 'instagram', 'Instagram'


class IntegrationStatus(models.TextChoices):
    """Integration status"""
    ACTIVE = 'active', 'Active'
    INACTIVE = 'inactive', 'Inactive'
    ERROR = 'error', 'Error'
    EXPIRED = 'expired', 'Expired'


class SocialIntegration(models.Model):
    """
    Social media platform integration configuration
    """
    platform = models.CharField(
        max_length=20,
        choices=IntegrationPlatform.choices,
        unique=True,
        db_index=True
    )
    
    # Meta API Credentials
    app_id = models.CharField(max_length=255)
    app_secret = models.CharField(max_length=255)
    access_token = models.TextField()
    page_id = models.CharField(max_length=255, blank=True)
    instagram_business_account_id = models.CharField(max_length=255, blank=True)
    
    # Webhook Configuration
    webhook_verify_token = models.CharField(max_length=255)
    webhook_url = models.URLField(blank=True)
    webhook_subscribed = models.BooleanField(default=False)
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=IntegrationStatus.choices,
        default=IntegrationStatus.INACTIVE,
        db_index=True
    )
    
    # Token Management
    token_expires_at = models.DateTimeField(null=True, blank=True)
    last_sync_at = models.DateTimeField(null=True, blank=True)
    last_error = models.TextField(blank=True)
    
    # Metadata
    metadata = models.JSONField(default=dict, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    
    class Meta:
        db_table = 'social_integrations'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_platform_display()} Integration"
    
    def is_token_valid(self):
        """Check if access token is still valid"""
        if not self.token_expires_at:
            return True
        return timezone.now() < self.token_expires_at


class WebhookEvent(models.Model):
    """
    Log of webhook events received from Meta
    """
    integration = models.ForeignKey(
        SocialIntegration,
        on_delete=models.CASCADE,
        related_name='webhook_events'
    )
    event_type = models.CharField(max_length=100, db_index=True)
    platform = models.CharField(max_length=20, choices=IntegrationPlatform.choices)
    payload = models.JSONField()
    processed = models.BooleanField(default=False)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        db_table = 'webhook_events'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['integration', '-created_at']),
            models.Index(fields=['processed', '-created_at']),
        ]
    
    def __str__(self):
        return f"{self.platform} - {self.event_type} at {self.created_at}"
