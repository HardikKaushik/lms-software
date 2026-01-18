"""
Views for conversations app
"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from .models import Conversation, Message, MessageTemplate
from .serializers import (
    ConversationSerializer, ConversationDetailSerializer,
    MessageSerializer, MessageTemplateSerializer
)
from .permissions import ConversationPermission


class ConversationViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Conversation management
    """
    queryset = Conversation.objects.filter(is_archived=False)
    permission_classes = [IsAuthenticated, ConversationPermission]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['platform', 'status', 'assigned_to', 'conversation_type', 'lead']
    search_fields = ['platform_user_name', 'platform_user_id']
    ordering_fields = ['last_message_at', 'created_at']
    ordering = ['-last_message_at']
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ConversationDetailSerializer
        return ConversationSerializer
    
    def get_queryset(self):
        user = self.request.user
        queryset = Conversation.objects.filter(is_archived=False)
        
        # Agents can only see assigned conversations
        if not (user.is_admin or user.is_super_admin):
            queryset = queryset.filter(assigned_to=user)
        
        return queryset
    
    @action(detail=True, methods=['post'])
    def assign(self, request, pk=None):
        """Assign conversation to an agent"""
        conversation = self.get_object()
        agent_id = request.data.get('agent_id')
        
        from users.models import User
        try:
            agent = User.objects.get(id=agent_id)
            conversation.assigned_to = agent
            conversation.save()
            serializer = self.get_serializer(conversation)
            return Response(serializer.data)
        except User.DoesNotExist:
            return Response({'error': 'Agent not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=True, methods=['post'])
    def link_lead(self, request, pk=None):
        """Link conversation to a lead"""
        conversation = self.get_object()
        lead_id = request.data.get('lead_id')
        
        from leads.models import Lead
        try:
            lead = Lead.objects.get(id=lead_id)
            conversation.lead = lead
            conversation.save()
            serializer = self.get_serializer(conversation)
            return Response(serializer.data)
        except Lead.DoesNotExist:
            return Response({'error': 'Lead not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=True, methods=['post'])
    def archive(self, request, pk=None):
        """Archive a conversation"""
        conversation = self.get_object()
        conversation.is_archived = True
        conversation.save()
        return Response({'message': 'Conversation archived'})
    
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """Mark conversation as read"""
        conversation = self.get_object()
        conversation.messages.filter(is_from_customer=True, status='unread').update(status='read')
        conversation.status = 'read'
        conversation.save()
        return Response({'message': 'Conversation marked as read'})


class MessageViewSet(viewsets.ModelViewSet):
    """ViewSet for Message management"""
    queryset = Message.objects.all()
    serializer_class = MessageSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['conversation', 'is_from_customer', 'status']
    ordering_fields = ['created_at']
    ordering = ['created_at']
    
    def get_queryset(self):
        conversation_id = self.request.query_params.get('conversation_id')
        if conversation_id:
            return Message.objects.filter(conversation_id=conversation_id)
        return Message.objects.none()
    
    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """Mark message as read"""
        message = self.get_object()
        message.status = 'read'
        message.save()
        return Response({'message': 'Message marked as read'})


class MessageTemplateViewSet(viewsets.ModelViewSet):
    """ViewSet for MessageTemplate management"""
    queryset = MessageTemplate.objects.filter(is_active=True)
    serializer_class = MessageTemplateSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['category', 'is_active']
    search_fields = ['name', 'content']
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
