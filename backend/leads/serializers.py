"""
Serializers for leads app
"""
from rest_framework import serializers
from users.serializers import UserSerializer
from .models import Lead, LeadActivity, LeadNote, FollowUp


class LeadSerializer(serializers.ModelSerializer):
    """Serializer for Lead model"""
    assigned_to_detail = UserSerializer(source='assigned_to', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    source_display = serializers.CharField(source='get_source_display', read_only=True)
    priority_display = serializers.CharField(source='get_priority_display', read_only=True)
    
    class Meta:
        model = Lead
        fields = [
            'id', 'full_name', 'email', 'phone', 'source', 'source_display',
            'campaign_id', 'ad_id', 'status', 'status_display', 'priority',
            'priority_display', 'assigned_to', 'assigned_to_detail', 'tags',
            'notes', 'created_at', 'updated_at', 'last_contacted_at',
            'converted_at', 'is_deleted'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'converted_at', 'is_deleted']


class LeadCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating leads"""
    class Meta:
        model = Lead
        fields = [
            'full_name', 'email', 'phone', 'source', 'campaign_id',
            'ad_id', 'status', 'priority', 'assigned_to', 'tags', 'notes'
        ]


class LeadActivitySerializer(serializers.ModelSerializer):
    """Serializer for LeadActivity model"""
    user_detail = UserSerializer(source='user', read_only=True)
    
    class Meta:
        model = LeadActivity
        fields = [
            'id', 'lead', 'user', 'user_detail', 'activity_type',
            'description', 'metadata', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class LeadNoteSerializer(serializers.ModelSerializer):
    """Serializer for LeadNote model"""
    user_detail = UserSerializer(source='user', read_only=True)
    
    class Meta:
        model = LeadNote
        fields = [
            'id', 'lead', 'user', 'user_detail', 'note',
            'is_important', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class FollowUpSerializer(serializers.ModelSerializer):
    """Serializer for FollowUp model"""
    assigned_to_detail = UserSerializer(source='assigned_to', read_only=True)
    lead_detail = LeadSerializer(source='lead', read_only=True)
    
    class Meta:
        model = FollowUp
        fields = [
            'id', 'lead', 'lead_detail', 'assigned_to', 'assigned_to_detail',
            'scheduled_at', 'notes', 'is_completed', 'completed_at', 'created_at'
        ]
        read_only_fields = ['id', 'completed_at', 'created_at']

