"""
Performance monitoring and diagnostics routes.

Provides endpoints to monitor application performance.
"""

from fastapi import APIRouter, Depends, Query
from typing import Optional

from ..auth import CurrentUser, get_current_user
from ..auth_config import AUTH_REQUIRED
from ..performance import get_performance_stats, get_queue_size


# All routes in this router require authentication by default
router = APIRouter(
    prefix="/api/performance",
    tags=["Performance"],
    dependencies=AUTH_REQUIRED
)


@router.get("/stats")
async def get_performance_statistics(
    metric_name: Optional[str] = None,
    user: CurrentUser = Depends(get_current_user)
):
    """
    Get performance statistics.
    
    **Requires authentication.**
    
    Args:
        metric_name: Filter by specific metric (optional)
        
    Returns:
        Performance statistics (avg, min, max, p50, p95, p99)
    """
    # TODO: Add admin role check
    
    stats = get_performance_stats(metric_name)
    
    return {
        "stats": stats,
        "background_queue_size": get_queue_size()
    }


@router.get("/endpoints")
async def get_endpoint_performance(
    user: CurrentUser = Depends(get_current_user)
):
    """
    Get performance metrics for each endpoint.
    
    **Requires authentication.**
    
    Returns:
        Response time statistics by endpoint
    """
    # TODO: Add admin role check
    
    stats = get_performance_stats()
    
    # Filter for endpoint metrics
    endpoint_stats = {
        key: value for key, value in stats.items()
        if key.startswith('endpoint:')
    }
    
    # Format for easier reading
    formatted = {}
    for key, value in endpoint_stats.items():
        endpoint = key.replace('endpoint:', '')
        formatted[endpoint] = {
            **value,
            'requests_count': value.get('count', 0),
            'avg_response_ms': round(value.get('avg', 0), 2),
            'p95_response_ms': round(value.get('p95', 0), 2),
            'p99_response_ms': round(value.get('p99', 0), 2)
        }
    
    return {"endpoints": formatted}


@router.get("/queue")
async def get_background_queue_status(
    user: CurrentUser = Depends(get_current_user)
):
    """
    Get background task queue status.
    
    **Requires authentication.**
    
    Returns:
        Current queue size and status
    """
    # TODO: Add admin role check
    
    queue_size = get_queue_size()
    
    return {
        "queue_size": queue_size,
        "status": "healthy" if queue_size < 100 else "warning" if queue_size < 500 else "critical"
    }

