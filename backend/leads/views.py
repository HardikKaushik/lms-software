"""
Views for leads app
"""
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.db import models
from .models import Lead, LeadActivity, LeadNote, FollowUp
from .serializers import (
    LeadSerializer, LeadCreateSerializer, LeadActivitySerializer,
    LeadNoteSerializer, FollowUpSerializer
)
from .permissions import LeadPermission


class LeadViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Lead management
    """
    queryset = Lead.objects.filter(is_deleted=False)
    permission_classes = [IsAuthenticated, LeadPermission]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'source', 'priority', 'assigned_to', 'is_deleted']
    search_fields = ['full_name', 'email', 'phone', 'notes']
    ordering_fields = ['created_at', 'updated_at', 'last_contacted_at']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return LeadCreateSerializer
        return LeadSerializer
    
    def get_queryset(self):
        user = self.request.user
        queryset = Lead.objects.filter(is_deleted=False)
        
        # Sales/Support agents can see assigned leads, unassigned leads, or leads they created
        if not (user.is_admin or user.is_super_admin):
            # Show leads assigned to user OR unassigned leads (assigned_to is None)
            queryset = queryset.filter(
                models.Q(assigned_to=user) | models.Q(assigned_to__isnull=True)
            )
        
        return queryset
    
    def perform_create(self, serializer):
        lead = serializer.save()
        # Log activity
        LeadActivity.objects.create(
            lead=lead,
            user=self.request.user,
            activity_type='created',
            description=f"Lead created by {self.request.user.username}"
        )
    
    def perform_update(self, serializer):
        old_status = self.get_object().status
        lead = serializer.save()
        new_status = lead.status
        
        # Log status change
        if old_status != new_status:
            LeadActivity.objects.create(
                lead=lead,
                user=self.request.user,
                activity_type='status_changed',
                description=f"Status changed from {old_status} to {new_status}",
                metadata={'old_status': old_status, 'new_status': new_status}
            )
        
        # Log conversion
        if new_status == 'converted' and old_status != 'converted':
            lead.converted_at = timezone.now()
            lead.save()
    
    @action(detail=True, methods=['post'])
    def soft_delete(self, request, pk=None):
        """Soft delete a lead"""
        lead = self.get_object()
        lead.soft_delete()
        LeadActivity.objects.create(
            lead=lead,
            user=request.user,
            activity_type='deleted',
            description=f"Lead deleted by {request.user.username}"
        )
        return Response({'message': 'Lead deleted successfully'})
    
    @action(detail=True, methods=['post'])
    def restore(self, request, pk=None):
        """Restore a soft-deleted lead"""
        lead = self.get_object()
        if not lead.is_deleted:
            return Response({'error': 'Lead is not deleted'}, status=status.HTTP_400_BAD_REQUEST)
        lead.restore()
        LeadActivity.objects.create(
            lead=lead,
            user=request.user,
            activity_type='restored',
            description=f"Lead restored by {request.user.username}"
        )
        return Response({'message': 'Lead restored successfully'})
    
    @action(detail=True, methods=['get'])
    def activities(self, request, pk=None):
        """Get lead activities"""
        lead = self.get_object()
        activities = LeadActivity.objects.filter(lead=lead)
        serializer = LeadActivitySerializer(activities, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        """Update lead status"""
        lead = self.get_object()
        new_status = request.data.get('status')
        
        if new_status not in dict(Lead._meta.get_field('status').choices):
            return Response({'error': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)
        
        old_status = lead.status
        lead.status = new_status
        lead.save()
        
        LeadActivity.objects.create(
            lead=lead,
            user=request.user,
            activity_type='status_changed',
            description=f"Status changed from {old_status} to {new_status}",
            metadata={'old_status': old_status, 'new_status': new_status}
        )
        
        serializer = LeadSerializer(lead)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def status_counts(self, request):
        """Get count of leads by status (for tab counts)"""
        from django.db.models import Count
        from .models import LeadStatus
        
        user = request.user
        queryset = Lead.objects.filter(is_deleted=False)
        
        # Apply same permission logic as get_queryset
        if not (user.is_admin or user.is_super_admin):
            queryset = queryset.filter(
                models.Q(assigned_to=user) | models.Q(assigned_to__isnull=True)
            )
        
        # Get counts for each status
        status_counts = queryset.values('status').annotate(count=Count('id'))
        
        # Convert to dictionary
        counts_dict = {item['status']: item['count'] for item in status_counts}
        
        # Get total count
        total_count = queryset.count()
        
        # Ensure all statuses are included (with 0 if no leads)
        result = {'all': total_count}
        for status_value, _ in LeadStatus.choices:
            result[status_value] = counts_dict.get(status_value, 0)
        
        return Response(result)


class LeadNoteViewSet(viewsets.ModelViewSet):
    """ViewSet for LeadNote management"""
    queryset = LeadNote.objects.all()
    serializer_class = LeadNoteSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        lead_id = self.request.query_params.get('lead_id')
        if lead_id:
            return LeadNote.objects.filter(lead_id=lead_id)
        return LeadNote.objects.none()
    
    def perform_create(self, serializer):
        note = serializer.save(user=self.request.user)
        # Log activity
        LeadActivity.objects.create(
            lead=note.lead,
            user=self.request.user,
            activity_type='note_added',
            description=f"Note added: {note.note[:50]}..."
        )


class FollowUpViewSet(viewsets.ModelViewSet):
    """ViewSet for FollowUp management"""
    queryset = FollowUp.objects.all()
    serializer_class = FollowUpSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['assigned_to', 'is_completed', 'lead']
    ordering_fields = ['scheduled_at']
    ordering = ['scheduled_at']
    
    def get_queryset(self):
        user = self.request.user
        queryset = FollowUp.objects.all()
        
        # Agents can only see their own follow-ups
        if not (user.is_admin or user.is_super_admin):
            queryset = queryset.filter(assigned_to=user)
        
        return queryset
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Mark follow-up as completed"""
        follow_up = self.get_object()
        follow_up.is_completed = True
        follow_up.completed_at = timezone.now()
        follow_up.save()
        
        LeadActivity.objects.create(
            lead=follow_up.lead,
            user=request.user,
            activity_type='follow_up_completed',
            description=f"Follow-up completed: {follow_up.notes[:50]}..."
        )
        
        serializer = self.get_serializer(follow_up)
        return Response(serializer.data)
