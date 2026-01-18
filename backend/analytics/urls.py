from django.urls import path
from .views import dashboard_stats, agent_performance

urlpatterns = [
    path('dashboard/', dashboard_stats, name='dashboard-stats'),
    path('agent-performance/', agent_performance, name='agent-performance'),
]

