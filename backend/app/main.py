"""
FastAPI server for OCR Translation Service.

This server provides endpoints for:
- Processing images with OCR and translation
- Authentication and user management
- Subscription and credit management
- Health checks
- Available languages list
"""

import os
import uuid
import shutil
import time
from pathlib import Path
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .models import (
    ProcessImageResponse,
    ErrorResponse,
    LanguagesResponse,
    HealthResponse,
    LayoutBlock,
    WordMapping,
    QuotaExceededResponse,
)
from .graph import process_image
from .utils import SUPPORTED_LANGUAGES, check_tesseract_available
from .database import check_supabase_connection
from .auth import CurrentUser, OptionalUser, get_current_user

# Import routers
from .routes.auth import router as auth_router
from .routes.subscription import router as subscription_router
from .routes.credits import router as credits_router
from .routes.usage import router as usage_router
from .webhooks.stripe import router as stripe_webhook_router

# Import services
from .services import subscription_service


# ======================================================
# LIFESPAN MANAGEMENT
# ======================================================

@asynccontextmanager
async def lifespan(application: FastAPI):
    """Manage application startup and shutdown."""
    settings = get_settings()
    
    # Create temp upload directory
    temp_dir = Path(settings.temp_upload_dir)
    temp_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"OCR Translation Service starting...")
    print(f"Tesseract available: {check_tesseract_available()}")
    print(f"OpenAI configured: {bool(settings.openai_api_key)}")
    print(f"Supabase configured: {bool(settings.supabase_url)}")
    print(f"Stripe configured: {bool(settings.stripe_secret_key)}")
    
    yield
    
    # Cleanup temp directory on shutdown
    if temp_dir.exists():
        shutil.rmtree(temp_dir, ignore_errors=True)
    
    print("OCR Translation Service shutting down...")


# ======================================================
# FASTAPI APPLICATION
# ======================================================

app = FastAPI(
    title="OCR Translation Service",
    description="Extract text from images and translate to multiple languages",
    version="2.0.0",
    lifespan=lifespan,
)

# CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router)
app.include_router(subscription_router)
app.include_router(credits_router)
app.include_router(usage_router)
app.include_router(stripe_webhook_router)


# ======================================================
# HEALTH CHECK
# ======================================================

@app.get("/api/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """
    Check the health status of the service.
    
    Returns information about:
    - Service status
    - Tesseract OCR availability
    - OpenAI API configuration
    - Supabase connection
    - Stripe configuration
    """
    settings = get_settings()
    
    return HealthResponse(
        status="healthy",
        tesseract_available=check_tesseract_available(),
        openai_configured=bool(settings.openai_api_key),
        supabase_connected=check_supabase_connection() if settings.supabase_url else False,
        stripe_configured=bool(settings.stripe_secret_key)
    )


@app.get("/api/languages", response_model=LanguagesResponse, tags=["Languages"])
async def get_languages():
    """
    Get list of supported languages for translation.
    
    Returns a list of language codes with their names.
    """
    return LanguagesResponse(languages=SUPPORTED_LANGUAGES)


# ======================================================
# OCR ENDPOINT (Protected)
# ======================================================

@app.post(
    "/api/ocr/process",
    response_model=ProcessImageResponse,
    responses={
        400: {"model": ErrorResponse},
        401: {"model": ErrorResponse},
        402: {"model": QuotaExceededResponse},
        500: {"model": ErrorResponse}
    },
    tags=["OCR"]
)
async def process_image_endpoint(
    file: UploadFile = File(..., description="Image file to process"),
    target_language: str = Form(default="en", description="Target language ISO code"),
    user: CurrentUser = Depends(get_current_user)
):
    """
    Process an uploaded image through OCR and translation pipeline.
    
    **Requires authentication.**
    
    This endpoint:
    1. Checks user's available credits
    2. Extracts text from the image using Tesseract OCR
    3. Falls back to Vision OCR if quality is low
    4. Cleans and structures the extracted text
    5. Translates to the target language
    6. Creates word-level mappings for interactive translation
    7. Records usage and deducts credits
    
    Returns:
    - Original and translated text
    - Layout blocks with structure information
    - Word mappings for the long-press feature
    - Quality and confidence scores
    - Remaining credits
    """
    settings = get_settings()
    start_time = time.time()
    
    # Check user's credit balance before processing
    has_credits, balance = subscription_service.check_user_credits(user.user_id, pages_needed=1)
    
    if not has_credits:
        # Return 402 Payment Required with upgrade options
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail={
                "error": "Quota exceeded",
                "message": "You have used all your available credits. Please upgrade your plan or purchase more credits.",
                "current_balance": balance.model_dump(),
                "upgrade_options": [p.model_dump() for p in subscription_service.get_available_plans()],
                "credit_packs": [p.model_dump() for p in subscription_service.get_available_credit_packs()]
            }
        )
    
    # Validate file type
    allowed_types = {"image/jpeg", "image/png", "image/gif", "image/webp"}
    content_type = file.content_type or ""
    
    if content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type: {content_type}. Allowed types: {', '.join(allowed_types)}"
        )
    
    # Validate target language
    valid_codes = {lang.code for lang in SUPPORTED_LANGUAGES}
    if target_language not in valid_codes:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid target language: {target_language}. Use one of: {', '.join(sorted(valid_codes))}"
        )
    
    # Save uploaded file temporarily
    temp_dir = Path(settings.temp_upload_dir)
    file_extension = Path(file.filename or "image.jpg").suffix or ".jpg"
    temp_filename = f"{uuid.uuid4()}{file_extension}"
    temp_path = temp_dir / temp_filename
    
    try:
        # Save file
        with open(temp_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Process image through pipeline
        result = process_image(str(temp_path), target_language)
        
        # Check for critical errors
        if not result.get("cleaned_text") and not result.get("raw_text"):
            raise HTTPException(
                status_code=500,
                detail="Failed to extract text from image"
            )
        
        # Calculate processing time
        processing_time_ms = int((time.time() - start_time) * 1000)
        
        # Build response
        translated_blocks = result.get("translated_blocks", [])
        word_mappings = result.get("word_mappings", [])
        
        # Combine translated text
        translated_text = "\n".join(
            block.get("translated_content", block.get("content", ""))
            for block in translated_blocks
        )
        
        # Estimate pages from text length
        cleaned_text = result.get("cleaned_text", "")
        pages_used = subscription_service.estimate_pages(cleaned_text)
        
        # Consume credits
        success, updated_balance = subscription_service.consume_credits(user.user_id, pages_used)
        
        if not success:
            # This shouldn't happen since we checked earlier, but handle it
            raise HTTPException(
                status_code=status.HTTP_402_PAYMENT_REQUIRED,
                detail="Failed to process credits"
            )
        
        # Record usage
        subscription_service.record_usage(
            user_id=user.user_id,
            pages_used=pages_used,
            source_language=result.get("source_lang"),
            target_language=target_language,
            ocr_quality=result.get("ocr_quality"),
            translation_confidence=result.get("confidence"),
            original_text=result.get("raw_text"),
            translated_text=translated_text,
            processing_time_ms=processing_time_ms
        )
        
        return ProcessImageResponse(
            success=True,
            original_text=result.get("raw_text", ""),
            cleaned_text=cleaned_text,
            translated_text=translated_text,
            source_language=result.get("source_lang", "unknown"),
            target_language=target_language,
            layout_blocks=[
                LayoutBlock(
                    block_type=block.get("block_type", "paragraph"),
                    content=block.get("content", ""),
                    translated_content=block.get("translated_content")
                )
                for block in translated_blocks
            ],
            word_mappings=[
                WordMapping(
                    original=mapping.get("original", ""),
                    translated=mapping.get("translated", ""),
                    position=mapping.get("position", 0)
                )
                for mapping in word_mappings
            ],
            ocr_quality=result.get("ocr_quality", 0.0),
            translation_confidence=result.get("confidence", 0.0),
            html_output=result.get("html_output", ""),
            pages_used=pages_used,
            remaining_credits=updated_balance.total_available
        )
        
    except HTTPException:
        raise
    except Exception as exception:
        raise HTTPException(
            status_code=500,
            detail=f"Processing failed: {str(exception)}"
        )
    finally:
        # Clean up temp file
        if temp_path.exists():
            temp_path.unlink()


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
