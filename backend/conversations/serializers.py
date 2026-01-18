"""
Serializers for conversations app
"""
from rest_framework import serializers
from users.serializers import UserSerializer
from leads.serializers import LeadSerializer
from .models import Conversation, Message, MessageTemplate


class MessageSerializer(serializers.ModelSerializer):
    """Serializer for Message model"""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Message
        fields = [
            'id', 'conversation', 'message_id', 'text', 'is_from_customer',
            'attachments', 'sender_id', 'sender_name', 'status', 'status_display',
            'metadata', 'created_at', 'received_at'
        ]
        read_only_fields = ['id', 'received_at']


class ConversationSerializer(serializers.ModelSerializer):
    """Serializer for Conversation model"""
    assigned_to_detail = UserSerializer(source='assigned_to', read_only=True)
    lead_detail = LeadSerializer(source='lead', read_only=True)
    platform_display = serializers.CharField(source='get_platform_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    conversation_type_display = serializers.CharField(source='get_conversation_type_display', read_only=True)
    unread_count = serializers.SerializerMethodField()
    last_message = serializers.SerializerMethodField()
    
    class Meta:
        model = Conversation
        fields = [
            'id', 'platform', 'platform_display', 'platform_conversation_id',
            'platform_user_id', 'platform_user_name', 'lead', 'lead_detail',
            'assigned_to', 'assigned_to_detail', 'conversation_type',
            'conversation_type_display', 'status', 'status_display',
            'is_archived', 'metadata', 'created_at', 'updated_at',
            'last_message_at', 'unread_count', 'last_message'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'last_message_at']
    
    def get_unread_count(self, obj):
        return obj.messages.filter(status='unread', is_from_customer=True).count()
    
    def get_last_message(self, obj):
        last_message = obj.messages.last()
        if last_message:
            return MessageSerializer(last_message).data
        return None


class ConversationDetailSerializer(ConversationSerializer):
    """Detailed serializer with messages"""
    messages = MessageSerializer(many=True, read_only=True)
    
    class Meta(ConversationSerializer.Meta):
        fields = ConversationSerializer.Meta.fields + ['messages']


class MessageTemplateSerializer(serializers.ModelSerializer):
    """Serializer for MessageTemplate model"""
    created_by_detail = UserSerializer(source='created_by', read_only=True)
    
    class Meta:
        model = MessageTemplate
        fields = [
            'id', 'name', 'content', 'category', 'created_by',
            'created_by_detail', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

