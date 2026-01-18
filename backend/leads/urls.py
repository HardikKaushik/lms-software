"""
URLs for leads app
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import LeadViewSet, LeadNoteViewSet, FollowUpViewSet

router = DefaultRouter()
router.register(r'', LeadViewSet, basename='lead')
router.register(r'notes', LeadNoteViewSet, basename='lead-note')
router.register(r'follow-ups', FollowUpViewSet, basename='follow-up')

urlpatterns = [
    path('', include(router.urls)),
]

