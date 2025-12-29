"""
Monitoring and error tracking system.

This module handles:
- Logging unexpected errors to database
- System metrics collection
- Performance monitoring
- Error categorization and grouping

Following clean architecture, this is the service/application layer
that delegates data access to the monitoring_repository (data layer).
"""

import hashlib
import traceback
import logging
from typing import Optional, Dict, Any
from datetime import datetime
from enum import Enum

from .repositories import monitoring_repository
from .security import hash_user_id_for_logging


logger = logging.getLogger(__name__)


class ErrorSeverity(str, Enum):
    """Error severity levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ErrorCategory(str, Enum):
    """Error categories for classification."""
    SYSTEM = "system"
    DATABASE = "database"
    EXTERNAL_API = "external_api"
    PAYMENT = "payment"
    OCR = "ocr"
    AUTH = "auth"
    OTHER = "other"


# Expected HTTP status codes (don't log these to database)
EXPECTED_STATUS_CODES = {
    400,  # Bad Request
    401,  # Unauthorized
    402,  # Payment Required
    403,  # Forbidden
    404,  # Not Found
    405,  # Method Not Allowed
    409,  # Conflict
    413,  # Payload Too Large
    422,  # Unprocessable Entity
    429,  # Too Many Requests
}


def is_expected_error(status_code: int) -> bool:
    """
    Check if a status code is an expected error (4xx that users can cause).
    
    Args:
        status_code: HTTP status code
        
    Returns:
        True if expected error, False if unexpected
    """
    return status_code in EXPECTED_STATUS_CODES


def generate_error_fingerprint(
    error_type: str,
    endpoint: str,
    error_message: str
) -> str:
    """
    Generate a unique fingerprint for grouping similar errors.
    
    Args:
        error_type: Exception class name
        endpoint: API endpoint
        error_message: Error message
        
    Returns:
        Hash fingerprint for grouping
    """
    # Combine key attributes and hash
    fingerprint_string = f"{error_type}:{endpoint}:{error_message[:100]}"
    return hashlib.sha256(fingerprint_string.encode()).hexdigest()[:16]


def categorize_error(
    exception: Exception,
    endpoint: Optional[str] = None
) -> ErrorCategory:
    """
    Automatically categorize error based on exception type and context.
    
    Args:
        exception: The exception that occurred
        endpoint: API endpoint where error occurred
        
    Returns:
        Error category
    """
    error_str = str(exception).lower()
    exception_type = type(exception).__name__.lower()
    
    # Database errors
    if any(keyword in exception_type for keyword in ['database', 'sql', 'connection']):
        return ErrorCategory.DATABASE
    
    # Payment errors
    if 'stripe' in error_str or 'payment' in error_str or 'invoice' in error_str:
        return ErrorCategory.PAYMENT
    
    # OCR errors
    if endpoint and '/ocr' in endpoint:
        return ErrorCategory.OCR
    if any(keyword in error_str for keyword in ['tesseract', 'ocr', 'image', 'vision']):
        return ErrorCategory.OCR
    
    # Auth errors
    if any(keyword in error_str for keyword in ['auth', 'token', 'jwt', 'unauthorized']):
        return ErrorCategory.AUTH
    
    # External API errors
    if any(keyword in error_str for keyword in ['openai', 'api', 'request', 'timeout']):
        return ErrorCategory.EXTERNAL_API
    
    # System errors
    if any(keyword in exception_type for keyword in ['system', 'os', 'memory', 'file']):
        return ErrorCategory.SYSTEM
    
    return ErrorCategory.OTHER


def determine_severity(
    exception: Exception,
    status_code: Optional[int] = None
) -> ErrorSeverity:
    """
    Determine error severity based on exception and status code.
    
    Args:
        exception: The exception that occurred
        status_code: HTTP status code if applicable
        
    Returns:
        Error severity level
    """
    error_str = str(exception).lower()
    exception_type = type(exception).__name__
    
    # Critical: Database connection, payment issues, data loss
    if any(keyword in error_str for keyword in [
        'database connection', 'connection refused', 'payment failed',
        'stripe', 'data loss', 'corruption'
    ]):
        return ErrorSeverity.CRITICAL
    
    # High: OCR failures, auth failures, external API failures
    if any(keyword in error_str for keyword in [
        'openai', 'ocr failed', 'authentication failed', 'quota exceeded'
    ]):
        return ErrorSeverity.HIGH
    
    # Medium: Most 500 errors
    if status_code and status_code >= 500:
        return ErrorSeverity.MEDIUM
    
    # Low: Other errors
    return ErrorSeverity.LOW


async def log_error_to_database(
    exception: Exception,
    endpoint: Optional[str] = None,
    method: Optional[str] = None,
    user_id: Optional[str] = None,
    request_id: Optional[str] = None,
    status_code: Optional[int] = None,
    additional_context: Optional[Dict[str, Any]] = None
) -> Optional[str]:
    """
    Log an unexpected error to the database.
    
    Only logs errors that are truly unexpected (5xx errors, system failures).
    Expected errors (4xx) are NOT logged to database.
    
    Args:
        exception: The exception that occurred
        endpoint: API endpoint where error occurred
        method: HTTP method
        user_id: User ID (will be anonymized)
        request_id: Unique request identifier
        status_code: HTTP status code
        additional_context: Additional context data
        
    Returns:
        Error log ID if logged, None if not logged
    """
    # Don't log expected errors to database
    if status_code and is_expected_error(status_code):
        return None
    
    try:
        # Categorize and determine severity
        category = categorize_error(exception, endpoint)
        severity = determine_severity(exception, status_code)
        
        # Generate error fingerprint for grouping
        error_type = type(exception).__name__
        error_message = str(exception)
        fingerprint = generate_error_fingerprint(error_type, endpoint or "", error_message)
        
        # Get stack trace (first 500 chars only)
        stack_trace = traceback.format_exc()
        stack_trace_summary = stack_trace[:500] if stack_trace else None
        
        # Anonymize user ID
        user_id_hash = None
        if user_id:
            user_id_hash = hash_user_id_for_logging(user_id)
        
        # Sanitize context data (remove sensitive info)
        sanitized_context = _sanitize_context(additional_context or {})
        
        # Log to database via repository (data layer)
        error_id = monitoring_repository.log_error_with_grouping(
            severity=severity.value,
            category=category.value,
            error_type=error_type,
            error_message=error_message[:500],
            endpoint=endpoint,
            method=method,
            user_id_hash=user_id_hash,
            request_id=request_id,
            stack_trace_summary=stack_trace_summary,
            context_data=sanitized_context,
            error_fingerprint=fingerprint
        )
        
        # Log to application logs as well
        logger.error(
            f"Error logged to database: {error_type} | "
            f"Category: {category.value} | Severity: {severity.value} | "
            f"Endpoint: {endpoint} | Error ID: {error_id}",
            exc_info=True
        )
        
        return error_id
        
    except Exception as logging_error:
        # If logging fails, log to application logs only
        logger.error(
            f"Failed to log error to database: {logging_error}",
            exc_info=True
        )
        return None


def _sanitize_context(context: Dict[str, Any]) -> Dict[str, Any]:
    """
    Remove sensitive information from context data.
    
    Args:
        context: Original context dictionary
        
    Returns:
        Sanitized context dictionary
    """
    sensitive_keys = {
        'password', 'token', 'api_key', 'secret', 'authorization',
        'credit_card', 'ssn', 'social_security', 'private_key'
    }
    
    sanitized = {}
    for key, value in context.items():
        key_lower = key.lower()
        if any(sensitive in key_lower for sensitive in sensitive_keys):
            sanitized[key] = '***REDACTED***'
        elif isinstance(value, dict):
            sanitized[key] = _sanitize_context(value)
        else:
            sanitized[key] = value
    
    return sanitized


async def log_system_metric(
    metric_name: str,
    metric_value: float,
    metric_unit: str = "count",
    endpoint: Optional[str] = None,
    user_id: Optional[str] = None,
    tags: Optional[Dict[str, Any]] = None
) -> bool:
    """
    Log a system metric to the database.
    
    Args:
        metric_name: Name of the metric (e.g., 'api_response_time')
        metric_value: Numeric value
        metric_unit: Unit of measurement (e.g., 'ms', 'count', 'bytes')
        endpoint: API endpoint
        user_id: User ID (will be anonymized)
        tags: Additional tags for filtering
        
    Returns:
        True if logged successfully
    """
    try:
        # Anonymize user ID
        user_id_hash = None
        if user_id:
            user_id_hash = hash_user_id_for_logging(user_id)
        
        # Log to database via repository
        return monitoring_repository.insert_system_metric(
            metric_name=metric_name,
            metric_value=metric_value,
            metric_unit=metric_unit,
            endpoint=endpoint,
            user_id_hash=user_id_hash,
            tags=tags or {}
        )
        
    except Exception as e:
        logger.error(f"Failed to log system metric: {e}")
        return False


async def log_api_request(
    endpoint: str,
    method: str,
    status_code: int,
    response_time_ms: int,
    user_id: Optional[str] = None,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
    referer: Optional[str] = None
) -> bool:
    """
    Log API request analytics.
    
    Args:
        endpoint: API endpoint
        method: HTTP method
        status_code: Response status code
        response_time_ms: Response time in milliseconds
        user_id: User ID (will be anonymized)
        ip_address: Client IP (will be hashed)
        user_agent: User agent string
        referer: Referer header
        
    Returns:
        True if logged successfully
    """
    try:
        # Anonymize identifiers
        user_id_hash = None
        if user_id:
            user_id_hash = hash_user_id_for_logging(user_id)
        
        ip_address_hash = None
        if ip_address:
            ip_address_hash = hashlib.sha256(ip_address.encode()).hexdigest()[:16]
        
        # Log to database via repository
        return monitoring_repository.insert_api_analytics(
            endpoint=endpoint,
            method=method,
            status_code=status_code,
            response_time_ms=response_time_ms,
            user_id_hash=user_id_hash,
            ip_address_hash=ip_address_hash,
            user_agent=user_agent,
            referer=referer
        )
        
    except Exception as e:
        logger.error(f"Failed to log API analytics: {e}")
        return False


async def log_health_check(
    status: str,
    tesseract_available: bool,
    openai_configured: bool,
    supabase_connected: bool,
    stripe_configured: bool,
    database_healthy: bool,
    response_time_ms: int,
    details: Optional[Dict[str, Any]] = None
) -> bool:
    """
    Log health check results.
    
    Args:
        status: Overall status ('healthy', 'degraded', 'unhealthy')
        tesseract_available: Tesseract OCR availability
        openai_configured: OpenAI API configuration status
        supabase_connected: Supabase connection status
        stripe_configured: Stripe configuration status
        database_healthy: Database health status
        response_time_ms: Health check response time
        details: Additional details
        
    Returns:
        True if logged successfully
    """
    try:
        # Log to database via repository
        return monitoring_repository.insert_health_check(
            status=status,
            tesseract_available=tesseract_available,
            openai_configured=openai_configured,
            supabase_connected=supabase_connected,
            stripe_configured=stripe_configured,
            database_healthy=database_healthy,
            response_time_ms=response_time_ms,
            details=details or {}
        )
        
    except Exception as e:
        logger.error(f"Failed to log health check: {e}")
        return False


async def get_error_stats(hours: int = 24) -> Dict[str, Any]:
    """
    Get error statistics for the specified time period.
    
    Args:
        hours: Number of hours to look back
        
    Returns:
        Error statistics dictionary
    """
    try:
        # Get stats from repository
        stats = monitoring_repository.get_error_stats(hours=hours)
        
        return {
            'stats': stats,
            'hours': hours
        }
        
    except Exception as e:
        logger.error(f"Failed to get error stats: {e}")
        return {'stats': [], 'hours': hours, 'error': str(e)}


async def get_recent_critical_errors(limit: int = 10) -> list:
    """
    Get recent critical errors.
    
    Args:
        limit: Maximum number of errors to return
        
    Returns:
        List of critical errors
    """
    try:
        # Get critical errors from repository
        return monitoring_repository.get_recent_critical_errors(limit=limit)
        
    except Exception as e:
        logger.error(f"Failed to get recent critical errors: {e}")
        return []

