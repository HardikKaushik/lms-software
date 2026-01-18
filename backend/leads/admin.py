"""
Admin configuration for leads app
"""
from django.contrib import admin
from .models import Lead, LeadActivity, LeadNote, FollowUp


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'email', 'source', 'status', 'priority', 'assigned_to', 'created_at']
    list_filter = ['source', 'status', 'priority', 'is_deleted', 'created_at']
    search_fields = ['full_name', 'email', 'phone']
    readonly_fields = ['created_at', 'updated_at', 'deleted_at']
    date_hierarchy = 'created_at'


@admin.register(LeadActivity)
class LeadActivityAdmin(admin.ModelAdmin):
    list_display = ['lead', 'user', 'activity_type', 'created_at']
    list_filter = ['activity_type', 'created_at']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'


@admin.register(LeadNote)
class LeadNoteAdmin(admin.ModelAdmin):
    list_display = ['lead', 'user', 'is_important', 'created_at']
    list_filter = ['is_important', 'created_at']
    search_fields = ['note']


@admin.register(FollowUp)
class FollowUpAdmin(admin.ModelAdmin):
    list_display = ['lead', 'assigned_to', 'scheduled_at', 'is_completed', 'created_at']
    list_filter = ['is_completed', 'scheduled_at', 'created_at']
    date_hierarchy = 'scheduled_at'
