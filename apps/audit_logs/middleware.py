"""
Audit log middleware for STOCKPRO.
"""
import json
from django.utils import timezone
from django.utils.deprecation import MiddlewareMixin


class AuditLogMiddleware(MiddlewareMixin):
    """
    Middleware to log user actions.
    Will be fully implemented later with the audit_logs app.
    """
    
    def process_request(self, request):
        # Store request start time
        request.start_time = timezone.now()
        return None
    
    def process_response(self, request, response):
        # Will log the request/response later
        return response