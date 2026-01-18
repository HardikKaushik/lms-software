"""
Admin configuration for social_integrations app
"""
from django.contrib import admin
from .models import SocialIntegration, WebhookEvent


@admin.register(SocialIntegration)
class SocialIntegrationAdmin(admin.ModelAdmin):
    list_display = ['platform', 'status', 'webhook_subscribed', 'last_sync_at', 'created_at']
    list_filter = ['platform', 'status', 'webhook_subscribed', 'created_at']
    readonly_fields = ['created_at', 'updated_at', 'last_sync_at']
    fieldsets = (
        ('Platform', {'fields': ('platform',)}),
        ('API Credentials', {'fields': ('app_id', 'app_secret', 'access_token', 'page_id', 'instagram_business_account_id')}),
        ('Webhook', {'fields': ('webhook_verify_token', 'webhook_url', 'webhook_subscribed')}),
        ('Status', {'fields': ('status', 'token_expires_at', 'last_sync_at', 'last_error')}),
        ('Metadata', {'fields': ('metadata',)}),
    )


@admin.register(WebhookEvent)
class WebhookEventAdmin(admin.ModelAdmin):
    list_display = ['platform', 'event_type', 'processed', 'created_at']
    list_filter = ['platform', 'event_type', 'processed', 'created_at']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'
