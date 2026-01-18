"""
Custom exception handlers for DRF
"""
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
import logging

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    Custom exception handler that provides consistent error responses
    """
    response = exception_handler(exc, context)
    
    if response is not None:
        # Extract error message from response.data
        error_message = 'An error occurred'
        if isinstance(response.data, dict):
            if 'detail' in response.data:
                error_message = response.data['detail']
            elif 'message' in response.data:
                error_message = response.data['message']
            elif 'non_field_errors' in response.data:
                error_message = response.data['non_field_errors'][0] if response.data['non_field_errors'] else error_message
        
        custom_response_data = {
            'error': error_message,
            'status_code': response.status_code,
            'details': response.data
        }
        response.data = custom_response_data
    
    return response

