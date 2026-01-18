"""
Services for Meta API integration
"""
import requests
import logging
from django.utils import timezone
from django.conf import settings
from .models import SocialIntegration, WebhookEvent
from conversations.models import Conversation, Message
from leads.models import Lead, LeadSource

logger = logging.getLogger(__name__)


class MetaAPIService:
    """Service for interacting with Meta Graph API"""
    
    def __init__(self, integration: SocialIntegration):
        self.integration = integration
        self.base_url = f"https://graph.facebook.com/{settings.META_API_VERSION}"
        self.access_token = integration.access_token
    
    def _make_request(self, endpoint, method='GET', params=None, data=None):
        """Make API request to Meta Graph API"""
        url = f"{self.base_url}/{endpoint}"
        params = params or {}
        params['access_token'] = self.access_token
        
        try:
            if method == 'GET':
                response = requests.get(url, params=params, timeout=30)
            elif method == 'POST':
                response = requests.post(url, params=params, json=data, timeout=30)
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Meta API request failed: {e}")
            raise
    
    def send_message(self, recipient_id, message_text, page_id=None):
        """Send a message via Messenger"""
        page_id = page_id or self.integration.page_id
        endpoint = f"{page_id}/messages"
        
        data = {
            'recipient': {'id': recipient_id},
            'message': {'text': message_text}
        }
        
        return self._make_request(endpoint, method='POST', data=data)
    
    def get_user_profile(self, user_id):
        """Get user profile information"""
        endpoint = user_id
        params = {
            'fields': 'id,name,first_name,last_name,profile_pic'
        }
        return self._make_request(endpoint, params=params)
    
    def get_conversations(self, limit=25):
        """Get recent conversations"""
        page_id = self.integration.page_id
        endpoint = f"{page_id}/conversations"
        params = {
            'fields': 'id,updated_time,message_count,participants',
            'limit': limit
        }
        return self._make_request(endpoint, params=params)
    
    def get_messages(self, conversation_id, limit=50):
        """Get messages from a conversation"""
        endpoint = f"{conversation_id}/messages"
        params = {
            'fields': 'id,message,from,created_time,attachments',
            'limit': limit
        }
        return self._make_request(endpoint, params=params)
    
    def subscribe_webhook(self, webhook_url):
        """Subscribe to webhooks"""
        endpoint = f"{self.integration.app_id}/subscriptions"
        data = {
            'object': 'page',
            'callback_url': webhook_url,
            'fields': 'messages,messaging_postbacks,messaging_optins',
            'verify_token': self.integration.webhook_verify_token
        }
        return self._make_request(endpoint, method='POST', data=data)


class WebhookProcessor:
    """Process webhook events from Meta"""
    
    @staticmethod
    def process_message_event(event_data, integration):
        """Process incoming message event"""
        try:
            entry = event_data.get('entry', [{}])[0]
            messaging = entry.get('messaging', [{}])[0]
            
            sender_id = messaging.get('sender', {}).get('id')
            recipient_id = messaging.get('recipient', {}).get('id')
            message_data = messaging.get('message', {})
            message_text = message_data.get('text', '')
            message_id = message_data.get('mid')
            timestamp = messaging.get('timestamp')
            
            # Get or create conversation
            platform_conversation_id = f"{integration.platform}_{sender_id}"
            conversation, created = Conversation.objects.get_or_create(
                platform_conversation_id=platform_conversation_id,
                defaults={
                    'platform': integration.platform,
                    'platform_user_id': sender_id,
                    'platform_user_name': sender_id,  # Will be updated with profile
                }
            )
            
            # Update conversation last message time
            from datetime import datetime
            conversation.last_message_at = datetime.fromtimestamp(timestamp / 1000)
            conversation.status = 'unread'
            conversation.save()
            
            # Create message
            message, msg_created = Message.objects.get_or_create(
                message_id=message_id,
                defaults={
                    'conversation': conversation,
                    'text': message_text,
                    'is_from_customer': True,
                    'sender_id': sender_id,
                    'sender_name': sender_id,
                    'status': 'unread',
                    'created_at': datetime.fromtimestamp(timestamp / 1000),
                }
            )
            
            # Try to link to existing lead or create new one
            if created or not conversation.lead:
                lead = WebhookProcessor._link_or_create_lead(
                    sender_id, integration.platform, conversation
                )
                if lead:
                    conversation.lead = lead
                    conversation.save()
            
            # Log webhook event
            WebhookEvent.objects.create(
                integration=integration,
                event_type='message',
                platform=integration.platform,
                payload=event_data,
                processed=True
            )
            
            return conversation, message
            
        except Exception as e:
            logger.error(f"Error processing message event: {e}")
            WebhookEvent.objects.create(
                integration=integration,
                event_type='message',
                platform=integration.platform,
                payload=event_data,
                processed=False,
                error_message=str(e)
            )
            raise
    
    @staticmethod
    def _link_or_create_lead(sender_id, platform, conversation):
        """Link conversation to existing lead or create new one"""
        try:
            # Try to find existing lead by platform user ID
            # This would require storing platform_user_id in lead metadata
            # For now, create a new lead if conversation doesn't have one
            
            if conversation.lead:
                return conversation.lead
            
            # Get user profile to extract name/email if possible
            # For now, create lead with minimal info
            lead = Lead.objects.create(
                full_name=conversation.platform_user_name or f"{platform} User",
                email=f"{sender_id}@{platform}.com",  # Placeholder
                source=LeadSource.FACEBOOK_DM if platform == 'facebook' else LeadSource.INSTAGRAM_DM,
                status='new',
            )
            
            return lead
            
        except Exception as e:
            logger.error(f"Error linking/creating lead: {e}")
            return None

