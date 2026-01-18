"""
Conversation models for the CRM system
"""
from django.db import models
from django.utils import timezone
from users.models import User
from leads.models import Lead


class ConversationPlatform(models.TextChoices):
    """Conversation platforms"""
    FACEBOOK = 'facebook', 'Facebook'
    INSTAGRAM = 'instagram', 'Instagram'
    EMAIL = 'email', 'Email'
    PHONE = 'phone', 'Phone'
    INTERNAL = 'internal', 'Internal'


class MessageStatus(models.TextChoices):
    """Message status"""
    UNREAD = 'unread', 'Unread'
    READ = 'read', 'Read'
    REPLIED = 'replied', 'Replied'
    PENDING = 'pending', 'Pending'


class ConversationType(models.TextChoices):
    """Conversation classification"""
    SALES = 'sales', 'Sales'
    SUPPORT = 'support', 'Support'
    SPAM = 'spam', 'Spam'
    GENERAL = 'general', 'General'


class Conversation(models.Model):
    """
    Conversation model for managing all conversations
    """
    # Platform Information
    platform = models.CharField(
        max_length=20,
        choices=ConversationPlatform.choices,
        db_index=True
    )
    platform_conversation_id = models.CharField(max_length=255, unique=True, db_index=True)
    platform_user_id = models.CharField(max_length=255, db_index=True)
    platform_user_name = models.CharField(max_length=255, blank=True)
    
    # Lead Association
    lead = models.ForeignKey(
        Lead,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='conversations',
        db_index=True
    )
    
    # Assignment
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_conversations',
        db_index=True
    )
    
    # Classification
    conversation_type = models.CharField(
        max_length=20,
        choices=ConversationType.choices,
        default=ConversationType.GENERAL,
        db_index=True
    )
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=MessageStatus.choices,
        default=MessageStatus.UNREAD,
        db_index=True
    )
    is_archived = models.BooleanField(default=False, db_index=True)
    
    # Metadata
    metadata = models.JSONField(default=dict, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_message_at = models.DateTimeField(null=True, blank=True, db_index=True)
    
    class Meta:
        db_table = 'conversations'
        ordering = ['-last_message_at', '-created_at']
        indexes = [
            models.Index(fields=['platform', 'status', '-last_message_at']),
            models.Index(fields=['assigned_to', 'status']),
            models.Index(fields=['lead', '-last_message_at']),
            models.Index(fields=['is_archived', '-last_message_at']),
        ]
    
    def __str__(self):
        return f"{self.platform} - {self.platform_user_name} ({self.platform_conversation_id})"


class Message(models.Model):
    """
    Individual messages within a conversation
    """
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages',
        db_index=True
    )
    
    # Message Content
    message_id = models.CharField(max_length=255, unique=True, db_index=True)
    text = models.TextField(blank=True)
    is_from_customer = models.BooleanField(default=True, db_index=True)
    
    # Attachments
    attachments = models.JSONField(default=list, blank=True)  # Store URLs or file paths
    
    # Sender Information
    sender_id = models.CharField(max_length=255)
    sender_name = models.CharField(max_length=255, blank=True)
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=MessageStatus.choices,
        default=MessageStatus.UNREAD,
        db_index=True
    )
    
    # Metadata
    metadata = models.JSONField(default=dict, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(db_index=True)
    received_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'messages'
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['conversation', 'created_at']),
            models.Index(fields=['message_id']),
            models.Index(fields=['is_from_customer', 'status']),
        ]
    
    def __str__(self):
        return f"Message {self.message_id} in {self.conversation}"


class MessageTemplate(models.Model):
    """
    Reusable message templates
    """
    name = models.CharField(max_length=255)
    content = models.TextField()
    category = models.CharField(max_length=50, blank=True)  # e.g., 'greeting', 'follow_up', 'closing'
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'message_templates'
        ordering = ['name']
    
    def __str__(self):
        return self.name
