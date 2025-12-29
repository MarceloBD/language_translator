"""
Application lifecycle management.

Handles startup and shutdown tasks for the FastAPI application.
"""

import asyncio
import shutil
import logging
from pathlib import Path

from .config import get_settings
from .utils import check_tesseract_available
from .performance import process_background_tasks, flush_batch_logs

logger = logging.getLogger(__name__)

# Global state for background task
background_processor_task = None


async def background_task_processor() -> None:
    """Background task processor that runs continuously."""
    while True:
        try:
            await process_background_tasks()
            await flush_batch_logs()
            await asyncio.sleep(5)
            
        except asyncio.CancelledError:
            break
            
        except Exception as exception:
            logger.error(f"Error in background task processor: {exception}")
            await asyncio.sleep(5)


async def startup_event() -> None:
    """Execute startup tasks."""
    global background_processor_task
    
    settings = get_settings()
    
    temp_dir = Path(settings.temp_upload_dir)
    temp_dir.mkdir(parents=True, exist_ok=True)
    
    logger.info("OCR Translation Service starting...")
    logger.info(f"Tesseract available: {check_tesseract_available()}")
    logger.info(f"OpenAI configured: {bool(settings.openai_api_key)}")
    logger.info(f"Supabase configured: {bool(settings.supabase_url)}")
    logger.info(f"Stripe configured: {bool(settings.stripe_secret_key)}")
    logger.info("Rate limiting enabled: 100 requests/minute (general), 10 requests/minute (OCR)")
    logger.info("Performance optimizations: Background tasks, caching, batch logging enabled")
    
    background_processor_task = asyncio.create_task(background_task_processor())
    logger.info("Background task processor started")


async def shutdown_event() -> None:
    """Execute shutdown tasks."""
    global background_processor_task
    
    logger.info("OCR Translation Service shutting down...")
    logger.info("Flushing background tasks...")
    
    await process_background_tasks()
    await flush_batch_logs()
    
    if background_processor_task:
        background_processor_task.cancel()
        try:
            await background_processor_task
        except asyncio.CancelledError:
            pass
    
    settings = get_settings()
    temp_dir = Path(settings.temp_upload_dir)
    if temp_dir.exists():
        shutil.rmtree(temp_dir, ignore_errors=True)
    
    logger.info("OCR Translation Service shutdown complete")


