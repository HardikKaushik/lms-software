from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from .models import AutomationRule
from .serializers import AutomationRuleSerializer

class AutomationRuleViewSet(viewsets.ModelViewSet):
    queryset = AutomationRule.objects.filter(is_active=True)
    serializer_class = AutomationRuleSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
