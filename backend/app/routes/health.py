"""
Health check routes for monitoring and Kubernetes probes.

Provides endpoints for:
- Liveness probe (is the app running?)
- Readiness probe (is the app ready to serve traffic?)
- Startup probe (has the app started successfully?)
- Detailed health check (comprehensive status)
"""

import time
import logging
from fastapi import APIRouter, HTTPException, Request

from ..config import get_settings
from ..models import HealthResponse
from ..utils import check_tesseract_available
from ..database import check_supabase_connection
from ..monitoring import log_health_check

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Health"])


@router.get("/health/live")
async def liveness_probe():
    """
    Kubernetes liveness probe.
    
    Checks if the application is alive and running.
    If this fails, Kubernetes will restart the pod.
    """
    return {"status": "alive"}


@router.get("/health/ready")
async def readiness_probe():
    """
    Kubernetes readiness probe.
    
    Checks if the application is ready to serve traffic.
    If this fails, Kubernetes won't route traffic to this pod.
    """
    settings = get_settings()
    
    db_ok = check_supabase_connection() if settings.supabase_url else False
    
    if not db_ok:
        raise HTTPException(
            status_code=503,
            detail="Service not ready: database unavailable"
        )
    
    return {"status": "ready", "database": "connected"}


@router.get("/health/startup")
async def startup_probe():
    """
    Kubernetes startup probe.
    
    Checks if the application has started successfully.
    Used for slow-starting containers.
    """
    return {"status": "started"}


@router.get("/api/health", response_model=HealthResponse)
async def health_check(request: Request):
    """
    Check the health status of the service.
    
    Returns information about:
    - Service status
    - Tesseract OCR availability
    - OpenAI API configuration
    - Supabase connection
    - Stripe configuration
    
    Also logs health check results to database for monitoring.
    """
    settings = get_settings()
    check_start = time.time()
    
    tesseract_available = check_tesseract_available()
    openai_configured = bool(settings.openai_api_key)
    supabase_connected = check_supabase_connection() if settings.supabase_url else False
    stripe_configured = bool(settings.stripe_secret_key)
    database_healthy = supabase_connected
    
    if all([tesseract_available, openai_configured, supabase_connected, stripe_configured]):
        status = "healthy"
    elif supabase_connected and openai_configured:
        status = "degraded"
    else:
        status = "unhealthy"
    
    response_time_ms = int((time.time() - check_start) * 1000)
    
    try:
        await log_health_check(
            status=status,
            tesseract_available=tesseract_available,
            openai_configured=openai_configured,
            supabase_connected=supabase_connected,
            stripe_configured=stripe_configured,
            database_healthy=database_healthy,
            response_time_ms=response_time_ms
        )
    except Exception as exception:
        logger.warning(f"Failed to log health check: {exception}")
    
    return HealthResponse(
        status=status,
        tesseract_available=tesseract_available,
        openai_configured=openai_configured,
        supabase_connected=supabase_connected,
        stripe_configured=stripe_configured
    )


