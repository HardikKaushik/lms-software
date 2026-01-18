"""
URLs for social_integrations app
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SocialIntegrationViewSet, WebhookEventViewSet, meta_webhook

router = DefaultRouter()
router.register(r'integrations', SocialIntegrationViewSet, basename='social-integration')
router.register(r'webhook-events', WebhookEventViewSet, basename='webhook-event')

urlpatterns = [
    path('', include(router.urls)),
    path('webhooks/meta/', meta_webhook, name='meta-webhook'),
]

