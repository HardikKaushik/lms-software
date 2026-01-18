"""
Analytics views
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Count, Q, Sum, Avg
from django.utils import timezone
from django.db.models.functions import TruncDate, TruncDay, TruncWeek, TruncMonth
from datetime import timedelta, datetime
from leads.models import Lead, LeadStatus, LeadSource
from conversations.models import Conversation, Message
from users.models import User

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_stats(request):
    """Get comprehensive dashboard statistics"""
    user = request.user
    
    # Lead statistics
    leads_queryset = Lead.objects.filter(is_deleted=False)
    if not (user.is_admin or user.is_super_admin):
        leads_queryset = leads_queryset.filter(
            Q(assigned_to=user) | Q(assigned_to__isnull=True)
        )
    
    total_leads = leads_queryset.count()
    
    # Leads by status with labels
    status_counts = {}
    for status_value, status_label in LeadStatus.choices:
        count = leads_queryset.filter(status=status_value).count()
        status_counts[status_value] = {
            'value': status_value,
            'label': status_label,
            'count': count
        }
    
    # Leads by source with labels
    source_counts = {}
    for source_value, source_label in LeadSource.choices:
        count = leads_queryset.filter(source=source_value).count()
        if count > 0:
            source_counts[source_value] = {
                'value': source_value,
                'label': source_label,
                'count': count
            }
    
    # Conversion stats
    converted_leads = leads_queryset.filter(status=LeadStatus.CONVERTED).count()
    conversion_rate = (converted_leads / total_leads * 100) if total_leads > 0 else 0
    
    # Leads over time (last 30 days)
    thirty_days_ago = timezone.now() - timedelta(days=30)
    leads_over_time = (
        leads_queryset
        .filter(created_at__gte=thirty_days_ago)
        .annotate(date=TruncDate('created_at'))
        .values('date')
        .annotate(count=Count('id'))
        .order_by('date')
    )
    
    # Leads by priority
    priority_counts = leads_queryset.values('priority').annotate(count=Count('id'))
    
    # Today's stats
    today = timezone.now().date()
    today_leads = leads_queryset.filter(created_at__date=today).count()
    today_converted = leads_queryset.filter(
        status=LeadStatus.CONVERTED,
        updated_at__date=today
    ).count()
    
    # This week's stats
    week_start = timezone.now() - timedelta(days=timezone.now().weekday())
    week_leads = leads_queryset.filter(created_at__gte=week_start).count()
    week_converted = leads_queryset.filter(
        status=LeadStatus.CONVERTED,
        updated_at__gte=week_start
    ).count()
    
    # This month's stats
    month_start = timezone.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    month_leads = leads_queryset.filter(created_at__gte=month_start).count()
    month_converted = leads_queryset.filter(
        status=LeadStatus.CONVERTED,
        updated_at__gte=month_start
    ).count()
    
    # Conversation statistics
    conversations_queryset = Conversation.objects.filter(is_archived=False)
    if not (user.is_admin or user.is_super_admin):
        conversations_queryset = conversations_queryset.filter(assigned_to=user)
    
    total_conversations = conversations_queryset.count()
    unread_conversations = conversations_queryset.filter(status='unread').count()
    
    # Recent leads (last 5)
    recent_leads = leads_queryset.order_by('-created_at')[:5].values(
        'id', 'full_name', 'email', 'status', 'created_at'
    )
    
    # Status progression data (funnel)
    funnel_data = []
    status_order = [
        LeadStatus.NEW,
        LeadStatus.CONTACTED,
        LeadStatus.FOLLOW_UP_SCHEDULED,
        LeadStatus.QUALIFIED,
        LeadStatus.PROPOSAL_SENT,
        LeadStatus.CONVERTED,
    ]
    
    for status in status_order:
        count = leads_queryset.filter(status=status).count()
        funnel_data.append({
            'status': dict(LeadStatus.choices)[status],
            'count': count
        })
    
    return Response({
        'leads': {
            'total': total_leads,
            'by_status': list(status_counts.values()),
            'by_source': list(source_counts.values()),
            'by_priority': list(priority_counts),
            'converted': converted_leads,
            'conversion_rate': round(conversion_rate, 2),
            'over_time': list(leads_over_time),
            'funnel': funnel_data,
            'today': {
                'created': today_leads,
                'converted': today_converted
            },
            'this_week': {
                'created': week_leads,
                'converted': week_converted
            },
            'this_month': {
                'created': month_leads,
                'converted': month_converted
            }
        },
        'conversations': {
            'total': total_conversations,
            'unread': unread_conversations
        },
        'recent_leads': list(recent_leads)
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def agent_performance(request):
    """Get agent performance metrics"""
    if not (request.user.is_admin or request.user.is_super_admin):
        return Response({'error': 'Permission denied'}, status=403)
    
    agents = User.objects.filter(role__in=['sales_agent', 'support_agent'])
    performance_data = []
    
    for agent in agents:
        assigned_leads = Lead.objects.filter(assigned_to=agent, is_deleted=False)
        converted_leads = assigned_leads.filter(status=LeadStatus.CONVERTED).count()
        total_leads = assigned_leads.count()
        
        performance_data.append({
            'agent_id': agent.id,
            'agent_name': agent.get_full_name() or agent.username,
            'total_leads': total_leads,
            'converted_leads': converted_leads,
            'conversion_rate': (converted_leads / total_leads * 100) if total_leads > 0 else 0
        })
    
    return Response(performance_data)
