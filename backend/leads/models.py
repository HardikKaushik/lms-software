"""
Lead models for the CRM system
"""
from django.db import models
from django.utils import timezone
from users.models import User


class LeadSource(models.TextChoices):
    """Lead source types"""
    WEBSITE_FORM = 'website_form', 'Website Form'
    FACEBOOK_ADS = 'facebook_ads', 'Facebook Ads'
    INSTAGRAM_ADS = 'instagram_ads', 'Instagram Ads'
    FACEBOOK_DM = 'facebook_dm', 'Facebook DM'
    INSTAGRAM_DM = 'instagram_dm', 'Instagram DM'
    MANUAL = 'manual', 'Manual'
    CSV_IMPORT = 'csv_import', 'CSV Import'


class LeadStatus(models.TextChoices):
    """Lead status options"""
    NEW = 'new', 'New'
    CONTACTED = 'contacted', 'Contacted'
    FOLLOW_UP_SCHEDULED = 'follow_up_scheduled', 'Follow-up Scheduled'
    QUALIFIED = 'qualified', 'Qualified'
    PROPOSAL_SENT = 'proposal_sent', 'Proposal Sent'
    CONVERTED = 'converted', 'Converted'
    LOST = 'lost', 'Lost'


class LeadPriority(models.TextChoices):
    """Lead priority levels"""
    LOW = 'low', 'Low'
    MEDIUM = 'medium', 'Medium'
    HIGH = 'high', 'High'


class Lead(models.Model):
    """
    Main Lead model
    """
    # Basic Information
    full_name = models.CharField(max_length=255, db_index=True)
    email = models.EmailField(db_index=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    
    # Lead Metadata
    source = models.CharField(
        max_length=20,
        choices=LeadSource.choices,
        default=LeadSource.MANUAL,
        db_index=True
    )
    campaign_id = models.CharField(max_length=100, blank=True, null=True)
    ad_id = models.CharField(max_length=100, blank=True, null=True)
    
    # Status & Assignment
    status = models.CharField(
        max_length=20,
        choices=LeadStatus.choices,
        default=LeadStatus.NEW,
        db_index=True
    )
    priority = models.CharField(
        max_length=10,
        choices=LeadPriority.choices,
        default=LeadPriority.MEDIUM,
        db_index=True
    )
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_leads',
        db_index=True
    )
    
    # Additional Data
    tags = models.JSONField(default=list, blank=True)
    notes = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_contacted_at = models.DateTimeField(null=True, blank=True)
    converted_at = models.DateTimeField(null=True, blank=True)
    
    # Soft Delete
    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'leads'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', '-created_at']),
            models.Index(fields=['assigned_to', 'status']),
            models.Index(fields=['source', '-created_at']),
            models.Index(fields=['is_deleted', '-created_at']),
        ]
    
    def __str__(self):
        return f"{self.full_name} ({self.email})"
    
    def soft_delete(self):
        """Soft delete the lead"""
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save()
    
    def restore(self):
        """Restore a soft-deleted lead"""
        self.is_deleted = False
        self.deleted_at = None
        self.save()


class LeadActivity(models.Model):
    """
    Activity log for leads
    """
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name='activities')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='lead_activities')
    activity_type = models.CharField(max_length=50)  # e.g., 'status_changed', 'note_added', 'contacted'
    description = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'lead_activities'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['lead', '-created_at']),
        ]
    
    def __str__(self):
        return f"{self.lead.full_name} - {self.activity_type}"


class LeadNote(models.Model):
    """
    Internal notes for leads (team-only)
    """
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name='lead_notes')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='notes')
    note = models.TextField()
    is_important = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'lead_notes'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Note for {self.lead.full_name} by {self.user.username if self.user else 'System'}"


class FollowUp(models.Model):
    """
    Scheduled follow-ups for leads
    """
    lead = models.ForeignKey(Lead, on_delete=models.CASCADE, related_name='follow_ups')
    assigned_to = models.ForeignKey(User, on_delete=models.CASCADE, related_name='follow_ups')
    scheduled_at = models.DateTimeField(db_index=True)
    notes = models.TextField(blank=True)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'follow_ups'
        ordering = ['scheduled_at']
        indexes = [
            models.Index(fields=['assigned_to', 'is_completed', 'scheduled_at']),
            models.Index(fields=['scheduled_at', 'is_completed']),
        ]
    
    def __str__(self):
        return f"Follow-up for {self.lead.full_name} on {self.scheduled_at}"
