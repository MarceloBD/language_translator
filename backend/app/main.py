"""
FastAPI server for OCR Translation Service.

This server provides endpoints for:
- Processing images with OCR and translation
- Authentication and user management
- Subscription and credit management
- Health checks
- Available languages list
"""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from prometheus_fastapi_instrumentator import Instrumentator
import json_logging

from .config import get_settings
from .security import setup_secure_logging
from .middleware import MonitoringAndSecurityMiddleware
from .lifecycle import startup_event, shutdown_event

# Import routers
from .routes.auth import router as auth_router
from .routes.subscription import router as subscription_router
from .routes.credits import router as credits_router
from .routes.usage import router as usage_router
from .routes.monitoring import router as monitoring_router
from .routes.performance import router as performance_router
from .routes.ocr_v1 import router as ocr_v1_router
from .routes.ws_v1 import router as ws_v1_router
from .routes.health import router as health_router
from .routes.languages import router as languages_router
from .webhooks.stripe import router as stripe_webhook_router


# ======================================================
# LOGGING CONFIGURATION
# ======================================================

setup_secure_logging()
logger = logging.getLogger(__name__)

try:
    json_logging.init_fastapi(enable_json=True)
    logger.info("JSON logging initialized")
except Exception as exception:
    logger.warning(f"JSON logging initialization failed: {exception}, using standard logging")


# ======================================================
# RATE LIMITING CONFIGURATION
# ======================================================

limiter = Limiter(key_func=get_remote_address, default_limits=["100/minute"])


# ======================================================
# FASTAPI APPLICATION
# ======================================================

app = FastAPI(
    title="OCR Translation Service",
    description="Extract text from images and translate to multiple languages",
    version="2.0.0",
)

# Register lifecycle events
app.add_event_handler("startup", startup_event)
app.add_event_handler("shutdown", shutdown_event)

# Configure rate limiter
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Add response compression middleware (before other middlewares)
app.add_middleware(GZipMiddleware, minimum_size=1024)

# Add monitoring and security middleware
app.add_middleware(MonitoringAndSecurityMiddleware)

# Initialize Prometheus metrics
try:
    Instrumentator().instrument(app).expose(app, endpoint="/metrics")
    logger.info("Prometheus metrics initialized at /metrics")
except Exception as exception:
    logger.warning(f"Prometheus initialization failed: {exception}")

# CORS middleware for frontend access
settings = get_settings()
allowed_origins = [
    settings.frontend_url,
    "http://localhost:8081",
    "http://localhost:19006",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Content-Type", "Authorization", "Accept"],
    max_age=3600,
)


# ======================================================
# ROUTERS
# ======================================================

app.include_router(health_router)
app.include_router(languages_router)
app.include_router(auth_router)
app.include_router(subscription_router)
app.include_router(credits_router)
app.include_router(usage_router)
app.include_router(monitoring_router)
app.include_router(performance_router)
app.include_router(ocr_v1_router)
app.include_router(ws_v1_router)
app.include_router(stripe_webhook_router)


# ======================================================
# DEVELOPMENT SERVER
# ======================================================

if __name__ == "__main__":
    import uvicorn
    
    settings = get_settings()
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
