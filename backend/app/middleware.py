"""
Middleware for monitoring, security, and request tracking.

This module contains HTTP middleware that:
- Generates unique request IDs
- Tracks request timing
- Validates client headers
- Adds security headers
- Logs API analytics
- Logs errors to database
"""

import uuid
import time
import hashlib
import logging
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from .security import hash_user_id_for_logging
from .monitoring import log_error_to_database
from .performance import add_to_batch_api_analytics, record_performance_metric, enqueue_background_task

logger = logging.getLogger(__name__)


class MonitoringAndSecurityMiddleware(BaseHTTPMiddleware):
    """
    Combined middleware for monitoring and security.
    
    This middleware:
    1. Generates unique request ID
    2. Tracks request timing
    3. Validates client headers (X-Client-Version, X-Platform)
    4. Adds security headers
    5. Logs API analytics
    6. Logs unexpected errors to database
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Process request and add monitoring/security features."""
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        
        start_time = time.time()
        
        self._validate_client_headers(request)
        
        try:
            response = await call_next(request)
            
            response_time_ms = int((time.time() - start_time) * 1000)
            
            self._add_security_headers(response, request_id)
            self._record_metrics(request, response, response_time_ms)
            self._log_analytics(request, response, response_time_ms)
            
            return response
            
        except Exception as exception:
            response_time_ms = int((time.time() - start_time) * 1000)
            
            self._log_error(exception, request, request_id, response_time_ms)
            
            raise
    
    def _validate_client_headers(self, request: Request) -> None:
        """Validate and store client headers for monitoring."""
        if request.url.path.startswith(("/health", "/docs", "/openapi.json", "/redoc")):
            return
        
        client_version = request.headers.get("X-Client-Version")
        client_platform = request.headers.get("X-Platform")
        
        if client_version:
            request.state.client_version = client_version
        
        if client_platform:
            request.state.client_platform = client_platform
        
        # Optional: Enforce minimum version (commented out by default)
        # MINIMUM_SUPPORTED_VERSION = "2.0.0"
        # if client_version:
        #     try:
        #         from packaging import version
        #         if version.parse(client_version) < version.parse(MINIMUM_SUPPORTED_VERSION):
        #             return Response(
        #                 content='{"error": "Client version too old. Please update the app."}',
        #                 status_code=426,
        #                 media_type="application/json"
        #             )
        #     except:
        #         pass
    
    def _add_security_headers(self, response: Response, request_id: str) -> None:
        """Add security headers to response."""
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        response.headers["X-Request-ID"] = request_id
        response.headers["X-API-Version"] = "v1"
    
    def _record_metrics(self, request: Request, response: Response, response_time_ms: int) -> None:
        """Record performance metrics."""
        record_performance_metric(f"endpoint:{request.url.path}", response_time_ms)
    
    def _log_analytics(self, request: Request, response: Response, response_time_ms: int) -> None:
        """Log API analytics using batch logging."""
        if response.status_code >= 500:
            return
        
        try:
            user_id_hash = None
            if hasattr(request.state, 'user_id'):
                user_id_hash = hash_user_id_for_logging(request.state.user_id)
            
            ip_hash = None
            if request.client:
                ip_hash = hashlib.sha256(request.client.host.encode()).hexdigest()[:16]
            
            add_to_batch_api_analytics(
                endpoint=str(request.url.path),
                method=request.method,
                status_code=response.status_code,
                response_time_ms=response_time_ms,
                user_id_hash=user_id_hash,
                ip_address_hash=ip_hash,
                user_agent=request.headers.get("user-agent"),
                referer=request.headers.get("referer"),
                client_version=getattr(request.state, 'client_version', None),
                client_platform=getattr(request.state, 'client_platform', None)
            )
        except Exception as exception:
            logger.warning(f"Failed to log analytics: {exception}")
    
    def _log_error(
        self, 
        exception: Exception, 
        request: Request, 
        request_id: str, 
        response_time_ms: int
    ) -> None:
        """Log unexpected error to database using background task."""
        try:
            enqueue_background_task(
                log_error_to_database,
                exception=exception,
                endpoint=str(request.url.path),
                method=request.method,
                user_id=getattr(request.state, 'user_id', None),
                request_id=request_id,
                status_code=500,
                additional_context={
                    "response_time_ms": response_time_ms,
                    "client_host": request.client.host if request.client else None
                }
            )
        except Exception as log_exception:
            logger.warning(f"Failed to enqueue error logging: {log_exception}")

