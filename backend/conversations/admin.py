"""
Admin configuration for conversations app
"""
from django.contrib import admin
from .models import Conversation, Message, MessageTemplate


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ['platform_user_name', 'platform', 'status', 'assigned_to', 'lead', 'last_message_at']
    list_filter = ['platform', 'status', 'conversation_type', 'is_archived', 'created_at']
    search_fields = ['platform_user_name', 'platform_user_id', 'platform_conversation_id']
    readonly_fields = ['created_at', 'updated_at', 'last_message_at']
    date_hierarchy = 'created_at'


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['conversation', 'sender_name', 'is_from_customer', 'status', 'created_at']
    list_filter = ['is_from_customer', 'status', 'created_at']
    search_fields = ['text', 'message_id', 'sender_name']
    readonly_fields = ['received_at']
    date_hierarchy = 'created_at'


@admin.register(MessageTemplate)
class MessageTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'created_by', 'is_active', 'created_at']
    list_filter = ['category', 'is_active', 'created_at']
    search_fields = ['name', 'content']
