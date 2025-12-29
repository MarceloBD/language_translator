"""
Monitoring and error dashboard routes.

These routes provide access to monitoring data for administrators.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import Optional
from datetime import datetime

from ..auth import CurrentUser, get_current_user
from ..auth_config import AUTH_REQUIRED
from ..monitoring import get_error_stats, get_recent_critical_errors
from ..repositories import monitoring_repository


# All routes in this router require authentication by default
router = APIRouter(
    prefix="/api/monitoring",
    tags=["Monitoring"],
    dependencies=AUTH_REQUIRED
)


@router.get("/errors/stats")
async def get_error_statistics(
    hours: int = Query(default=24, ge=1, le=168),  # 1 hour to 7 days
    user: CurrentUser = Depends(get_current_user)
):
    """
    Get error statistics for the specified time period.
    
    **Requires authentication.**
    
    Args:
        hours: Number of hours to look back (1-168)
        
    Returns:
        Error statistics grouped by category and severity
    """
    # TODO: Add admin role check here if needed
    # if user.role != "admin":
    #     raise HTTPException(status_code=403, detail="Admin access required")
    
    stats = await get_error_stats(hours=hours)
    return stats


@router.get("/errors/critical")
async def get_critical_errors(
    limit: int = Query(default=10, ge=1, le=50),
    user: CurrentUser = Depends(get_current_user)
):
    """
    Get recent critical errors.
    
    **Requires authentication.**
    
    Args:
        limit: Maximum number of errors to return (1-50)
        
    Returns:
        List of recent critical errors
    """
    # TODO: Add admin role check here if needed
    
    errors = await get_recent_critical_errors(limit=limit)
    return {"errors": errors, "count": len(errors)}


@router.get("/errors/unresolved")
async def get_unresolved_errors(
    user: CurrentUser = Depends(get_current_user)
):
    """
    Get all unresolved errors.
    
    **Requires authentication.**
    
    Returns:
        List of unresolved errors
    """
    # TODO: Add admin role check here if needed
    
    try:
        errors = monitoring_repository.get_unresolved_errors(limit=50)
        return {"errors": errors, "count": len(errors)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch unresolved errors: {str(e)}")


@router.patch("/errors/{error_id}/resolve")
async def mark_error_resolved(
    error_id: str,
    notes: Optional[str] = None,
    user: CurrentUser = Depends(get_current_user)
):
    """
    Mark an error as resolved.
    
    **Requires authentication.**
    
    Args:
        error_id: Error log ID
        notes: Resolution notes
        
    Returns:
        Updated error log
    """
    # TODO: Add admin role check here if needed
    
    try:
        error = monitoring_repository.mark_error_resolved(
            error_id=error_id,
            resolved_by=user.user_id,
            notes=notes
        )
        
        if not error:
            raise HTTPException(status_code=404, detail="Error log not found")
        
        return {"message": "Error marked as resolved", "error": error}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to resolve error: {str(e)}")


@router.get("/health/history")
async def get_health_check_history(
    hours: int = Query(default=24, ge=1, le=168),
    user: CurrentUser = Depends(get_current_user)
):
    """
    Get health check history.
    
    **Requires authentication.**
    
    Args:
        hours: Number of hours to look back
        
    Returns:
        Health check history
    """
    # TODO: Add admin role check here if needed
    
    try:
        health_overview = monitoring_repository.get_system_health_overview()
        return {"health_overview": health_overview}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch health history: {str(e)}")


@router.get("/performance/endpoints")
async def get_endpoint_performance(
    user: CurrentUser = Depends(get_current_user)
):
    """
    Get performance metrics by endpoint.
    
    **Requires authentication.**
    
    Returns:
        Performance metrics for each endpoint
    """
    # TODO: Add admin role check here if needed
    
    try:
        endpoints = monitoring_repository.get_api_performance_by_endpoint()
        return {"endpoints": endpoints}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch endpoint performance: {str(e)}")


@router.get("/metrics/recent")
async def get_recent_metrics(
    metric_name: Optional[str] = None,
    limit: int = Query(default=100, ge=1, le=1000),
    user: CurrentUser = Depends(get_current_user)
):
    """
    Get recent system metrics.
    
    **Requires authentication.**
    
    Args:
        metric_name: Filter by metric name (optional)
        limit: Maximum number of metrics to return
        
    Returns:
        Recent system metrics
    """
    # TODO: Add admin role check here if needed
    
    try:
        metrics = monitoring_repository.get_recent_metrics(
            metric_name=metric_name,
            limit=limit
        )
        
        return {"metrics": metrics, "count": len(metrics)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch metrics: {str(e)}")

