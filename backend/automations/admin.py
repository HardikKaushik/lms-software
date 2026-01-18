from django.contrib import admin
from .models import AutomationRule

@admin.register(AutomationRule)
class AutomationRuleAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active', 'auto_assign_to', 'created_by', 'created_at']
    list_filter = ['is_active', 'created_at']
