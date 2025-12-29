"""
Monitoring repository - Data access layer for monitoring and error tracking

This repository handles all database operations for monitoring tables:
- monitoring_error_logs
- monitoring_system_metrics
- monitoring_api_analytics
- monitoring_health_checks

All monitoring tables use the 'monitoring_' prefix for organization.
"""

import hashlib
from typing import Optional, Dict, Any, List
from ..database import get_supabase_admin


def log_error_with_grouping(
    severity: str,
    category: str,
    error_type: str,
    error_message: str,
    endpoint: Optional[str] = None,
    method: Optional[str] = None,
    user_id_hash: Optional[str] = None,
    request_id: Optional[str] = None,
    stack_trace_summary: Optional[str] = None,
    context_data: Optional[Dict[str, Any]] = None,
    error_fingerprint: Optional[str] = None
) -> Optional[str]:
    """
    Log an error to the database using the stored procedure.
    
    Args:
        severity: Error severity level
        category: Error category
        error_type: Exception class name
        error_message: Error message
        endpoint: API endpoint
        method: HTTP method
        user_id_hash: Anonymized user ID
        request_id: Unique request identifier
        stack_trace_summary: Stack trace summary
        context_data: Additional context
        error_fingerprint: Error fingerprint for grouping
        
    Returns:
        Error log ID if successful, None otherwise
    """
    supabase = get_supabase_admin()
    result = supabase.rpc(
        'log_error_with_grouping',
        {
            'p_severity': severity,
            'p_category': category,
            'p_error_type': error_type,
            'p_error_message': error_message[:500],
            'p_endpoint': endpoint,
            'p_method': method,
            'p_user_id_hash': user_id_hash,
            'p_request_id': request_id,
            'p_stack_trace_summary': stack_trace_summary,
            'p_context_data': context_data or {},
            'p_error_fingerprint': error_fingerprint
        }
    ).execute()
    
    return result.data if result.data else None


def insert_system_metric(
    metric_name: str,
    metric_value: float,
    metric_unit: str = "count",
    endpoint: Optional[str] = None,
    user_id_hash: Optional[str] = None,
    tags: Optional[Dict[str, Any]] = None
) -> bool:
    """
    Insert a system metric into the database.
    
    Args:
        metric_name: Name of the metric
        metric_value: Numeric value
        metric_unit: Unit of measurement
        endpoint: API endpoint
        user_id_hash: Anonymized user ID
        tags: Additional tags
        
    Returns:
        True if successful, False otherwise
    """
    supabase = get_supabase_admin()
    result = supabase.table('monitoring_system_metrics').insert({
        'metric_name': metric_name,
        'metric_value': metric_value,
        'metric_unit': metric_unit,
        'endpoint': endpoint,
        'user_id_hash': user_id_hash,
        'tags': tags or {}
    }).execute()
    
    return bool(result.data)


def insert_api_analytics(
    endpoint: str,
    method: str,
    status_code: int,
    response_time_ms: int,
    user_id_hash: Optional[str] = None,
    ip_address_hash: Optional[str] = None,
    user_agent: Optional[str] = None,
    referer: Optional[str] = None
) -> bool:
    """
    Insert API analytics into the database.
    
    Args:
        endpoint: API endpoint
        method: HTTP method
        status_code: Response status code
        response_time_ms: Response time in milliseconds
        user_id_hash: Anonymized user ID
        ip_address_hash: Hashed IP address
        user_agent: User agent string
        referer: Referer header
        
    Returns:
        True if successful, False otherwise
    """
    supabase = get_supabase_admin()
    result = supabase.table('monitoring_api_analytics').insert({
        'endpoint': endpoint,
        'method': method,
        'status_code': status_code,
        'response_time_ms': response_time_ms,
        'user_id_hash': user_id_hash,
        'ip_address_hash': ip_address_hash,
        'user_agent': user_agent[:255] if user_agent else None,
        'referer': referer[:255] if referer else None
    }).execute()
    
    return bool(result.data)


def batch_insert_api_analytics(analytics_list: List[Dict[str, Any]]) -> bool:
    """
    Batch insert API analytics records.
    
    Args:
        analytics_list: List of analytics dictionaries
        
    Returns:
        True if successful, False otherwise
    """
    if not analytics_list:
        return True
    
    supabase = get_supabase_admin()
    result = supabase.table('monitoring_api_analytics').insert(analytics_list).execute()
    
    return bool(result.data)


def batch_insert_system_metrics(metrics_list: List[Dict[str, Any]]) -> bool:
    """
    Batch insert system metrics records.
    
    Args:
        metrics_list: List of metric dictionaries
        
    Returns:
        True if successful, False otherwise
    """
    if not metrics_list:
        return True
    
    supabase = get_supabase_admin()
    result = supabase.table('monitoring_system_metrics').insert(metrics_list).execute()
    
    return bool(result.data)


def insert_health_check(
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
    Insert a health check record into the database.
    
    Args:
        status: Overall status
        tesseract_available: Tesseract OCR availability
        openai_configured: OpenAI API configuration status
        supabase_connected: Supabase connection status
        stripe_configured: Stripe configuration status
        database_healthy: Database health status
        response_time_ms: Health check response time
        details: Additional details
        
    Returns:
        True if successful, False otherwise
    """
    supabase = get_supabase_admin()
    result = supabase.table('monitoring_health_checks').insert({
        'status': status,
        'tesseract_available': tesseract_available,
        'openai_configured': openai_configured,
        'supabase_connected': supabase_connected,
        'stripe_configured': stripe_configured,
        'database_healthy': database_healthy,
        'response_time_ms': response_time_ms,
        'details': details or {}
    }).execute()
    
    return bool(result.data)


def get_error_stats(hours: int = 24) -> List[Dict[str, Any]]:
    """
    Get error statistics for the specified time period.
    
    Args:
        hours: Number of hours to look back
        
    Returns:
        List of error statistics
    """
    supabase = get_supabase_admin()
    result = supabase.rpc('get_error_stats', {'p_hours': hours}).execute()
    
    return result.data if result.data else []


def get_recent_critical_errors(limit: int = 10) -> List[Dict[str, Any]]:
    """
    Get recent critical errors.
    
    Args:
        limit: Maximum number of errors to return
        
    Returns:
        List of critical errors
    """
    supabase = get_supabase_admin()
    result = supabase.from_('monitoring_recent_critical_errors').select('*').limit(limit).execute()
    
    return result.data if result.data else []


def get_unresolved_errors(limit: int = 50) -> List[Dict[str, Any]]:
    """
    Get all unresolved errors.
    
    Args:
        limit: Maximum number of errors to return
        
    Returns:
        List of unresolved errors
    """
    supabase = get_supabase_admin()
    result = supabase.from_('monitoring_error_logs').select('*').eq('resolved', False).order('occurred_at', desc=True).limit(limit).execute()
    
    return result.data if result.data else []


def mark_error_resolved(
    error_id: str,
    resolved_by: str,
    notes: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    """
    Mark an error as resolved.
    
    Args:
        error_id: Error log ID
        resolved_by: User ID who resolved it
        notes: Resolution notes
        
    Returns:
        Updated error log or None
    """
    from datetime import datetime
    
    supabase = get_supabase_admin()
    result = supabase.from_('monitoring_error_logs').update({
        'resolved': True,
        'resolved_at': datetime.utcnow().isoformat(),
        'resolved_by': resolved_by,
        'notes': notes
    }).eq('id', error_id).execute()
    
    return result.data[0] if result.data else None


def get_system_health_overview() -> List[Dict[str, Any]]:
    """
    Get system health overview.
    
    Returns:
        List of health overview data
    """
    supabase = get_supabase_admin()
    result = supabase.from_('monitoring_system_health_overview').select('*').execute()
    
    return result.data if result.data else []


def get_api_performance_by_endpoint() -> List[Dict[str, Any]]:
    """
    Get API performance metrics by endpoint.
    
    Returns:
        List of performance metrics per endpoint
    """
    supabase = get_supabase_admin()
    result = supabase.from_('monitoring_api_performance_by_endpoint').select('*').execute()
    
    return result.data if result.data else []


def get_recent_metrics(
    metric_name: Optional[str] = None,
    limit: int = 100
) -> List[Dict[str, Any]]:
    """
    Get recent system metrics.
    
    Args:
        metric_name: Filter by metric name (optional)
        limit: Maximum number of metrics to return
        
    Returns:
        List of system metrics
    """
    supabase = get_supabase_admin()
    query = supabase.from_('monitoring_system_metrics').select('*').order('recorded_at', desc=True).limit(limit)
    
    if metric_name:
        query = query.eq('metric_name', metric_name)
    
    result = query.execute()
    
    return result.data if result.data else []

