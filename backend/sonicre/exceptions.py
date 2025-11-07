"""
Custom exception handlers for Sonicre API
"""
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    """
    Custom exception handler that returns structured error responses
    """
    response = exception_handler(exc, context)
    
    if response is not None:
        custom_response_data = {
            'error': True,
            'message': str(exc),
            'detail': response.data
        }
        response.data = custom_response_data
    
    return response


class QuotaExceededError(Exception):
    """Raised when user quota is exceeded"""
    pass


class SystemConfigMissingError(Exception):
    """Raised when SystemConfig is not initialized"""
    pass
