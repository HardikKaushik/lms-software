"""
Serializers for social_integrations app
"""
from rest_framework import serializers
from .models import SocialIntegration, WebhookEvent


class SocialIntegrationSerializer(serializers.ModelSerializer):
    """Serializer for SocialIntegration model"""
    platform_display = serializers.CharField(source='get_platform_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    is_token_valid = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = SocialIntegration
        fields = [
            'id', 'platform', 'platform_display', 'app_id', 'page_id',
            'instagram_business_account_id', 'webhook_url', 'webhook_subscribed',
            'status', 'status_display', 'token_expires_at', 'last_sync_at',
            'last_error', 'metadata', 'is_token_valid', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'last_sync_at', 'last_error']
        extra_kwargs = {
            'app_secret': {'write_only': True},
            'access_token': {'write_only': True},
        }


class SocialIntegrationCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating social integrations"""
    class Meta:
        model = SocialIntegration
        fields = [
            'platform', 'app_id', 'app_secret', 'access_token',
            'page_id', 'instagram_business_account_id', 'webhook_verify_token'
        ]


class WebhookEventSerializer(serializers.ModelSerializer):
    """Serializer for WebhookEvent model"""
    platform_display = serializers.CharField(source='get_platform_display', read_only=True)
    
    class Meta:
        model = WebhookEvent
        fields = [
            'id', 'integration', 'event_type', 'platform', 'platform_display',
            'payload', 'processed', 'error_message', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

