"""
Views for social_integrations app
"""
import logging
import json
import hmac
import hashlib
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse
from django.conf import settings
from .models import SocialIntegration, WebhookEvent
from .serializers import SocialIntegrationSerializer, SocialIntegrationCreateSerializer, WebhookEventSerializer
from .services import MetaAPIService, WebhookProcessor

logger = logging.getLogger(__name__)


class SocialIntegrationViewSet(viewsets.ModelViewSet):
    """
    ViewSet for SocialIntegration management
    """
    queryset = SocialIntegration.objects.all()
    permission_classes = [IsAuthenticated, IsAdminUser]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return SocialIntegrationCreateSerializer
        return SocialIntegrationSerializer
    
    @action(detail=True, methods=['post'])
    def test_connection(self, request, pk=None):
        """Test Meta API connection"""
        integration = self.get_object()
        try:
            service = MetaAPIService(integration)
            # Test by getting page info
            result = service._make_request(integration.page_id, params={'fields': 'id,name'})
            return Response({'success': True, 'data': result})
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def subscribe_webhook(self, request, pk=None):
        """Subscribe to webhooks"""
        integration = self.get_object()
        webhook_url = request.data.get('webhook_url')
        
        if not webhook_url:
            return Response({'error': 'webhook_url is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            service = MetaAPIService(integration)
            result = service.subscribe_webhook(webhook_url)
            integration.webhook_url = webhook_url
            integration.webhook_subscribed = True
            integration.save()
            return Response({'success': True, 'data': result})
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def send_message(self, request, pk=None):
        """Send a message via Meta API"""
        integration = self.get_object()
        recipient_id = request.data.get('recipient_id')
        message_text = request.data.get('message')
        
        if not recipient_id or not message_text:
            return Response({'error': 'recipient_id and message are required'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        try:
            service = MetaAPIService(integration)
            result = service.send_message(recipient_id, message_text)
            return Response({'success': True, 'data': result})
        except Exception as e:
            return Response({'success': False, 'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'POST'])
@permission_classes([])
@csrf_exempt
def meta_webhook(request):
    """
    Webhook endpoint for Meta (Facebook/Instagram)
    Handles both verification and event processing
    """
    if request.method == 'GET':
        # Webhook verification
        mode = request.GET.get('hub.mode')
        token = request.GET.get('hub.verify_token')
        challenge = request.GET.get('hub.challenge')
        
        # Get integration (assuming Facebook for now)
        try:
            integration = SocialIntegration.objects.get(platform='facebook')
            if mode == 'subscribe' and token == integration.webhook_verify_token:
                return HttpResponse(challenge, content_type='text/plain')
            else:
                return HttpResponse('Verification failed', status=403)
        except SocialIntegration.DoesNotExist:
            return HttpResponse('Integration not found', status=404)
    
    elif request.method == 'POST':
        # Process webhook event
        try:
            body = request.body.decode('utf-8')
            signature = request.META.get('HTTP_X_HUB_SIGNATURE_256', '')
            
            # Verify signature
            if not _verify_signature(body, signature):
                return HttpResponse('Invalid signature', status=403)
            
            event_data = json.loads(body)
            
            # Get integration
            entry = event_data.get('entry', [{}])[0]
            page_id = entry.get('id')
            
            try:
                integration = SocialIntegration.objects.get(page_id=page_id)
            except SocialIntegration.DoesNotExist:
                return HttpResponse('Integration not found', status=404)
            
            # Process message event
            if 'messaging' in entry:
                WebhookProcessor.process_message_event(event_data, integration)
            
            return HttpResponse('OK', status=200)
            
        except Exception as e:
            logger.error(f"Webhook processing error: {e}")
            return HttpResponse('Error processing webhook', status=500)
    
    return HttpResponse('Method not allowed', status=405)


def _verify_signature(payload, signature):
    """Verify webhook signature from Meta"""
    if not signature:
        return False
    
    try:
        # Get app secret from settings or integration
        app_secret = settings.META_APP_SECRET
        expected_signature = 'sha256=' + hmac.new(
            app_secret.encode('utf-8'),
            payload.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(signature, expected_signature)
    except Exception:
        return False


class WebhookEventViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing webhook events"""
    queryset = WebhookEvent.objects.all()
    serializer_class = WebhookEventSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
