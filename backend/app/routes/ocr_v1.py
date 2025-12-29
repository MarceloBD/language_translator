"""
OCR API Version 1 - Current implementation.

This is the current stable API. All existing clients use this version.
"""

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends, status, Request
from pathlib import Path
import time
import uuid

from ..models.ocr import ProcessImageResponse, ErrorResponse, QuotaExceededResponse
from ..models import SupportedLanguage
from ..auth import CurrentUser, get_current_user
from ..auth_config import AUTH_REQUIRED
from ..services import subscription_service
from ..config import get_settings
from ..usecases.ocr import process_image
from ..container import container
from ..security import is_allowed_image_type, hash_user_id_for_logging
from ..monitoring import log_error_to_database
from ..performance import enqueue_background_task


# All routes in this router require authentication by default
router = APIRouter(
    prefix="/api/v1",
    tags=["OCR v1"],
    dependencies=AUTH_REQUIRED
)


@router.post(
    "/ocr/process",
    response_model=ProcessImageResponse,
    responses={
        400: {"model": ErrorResponse},
        401: {"model": ErrorResponse},
        402: {"model": QuotaExceededResponse},
        413: {"model": ErrorResponse},
        429: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def process_image_v1(
    request: Request,
    file: UploadFile = File(..., description="Image file to process (max 10MB)"),
    target_language: SupportedLanguage = Form(default=SupportedLanguage.EN, description="Target language ISO code"),
    user: CurrentUser = Depends(get_current_user)
):
    """
    Process an uploaded image through OCR and translation pipeline - Version 1.
    
    **Version:** 1.0.0 (Stable)
    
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
    
    # Log OCR request (anonymized)
    user_hash = hash_user_id_for_logging(user.user_id)
    
    # Security: Validate file size
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
    file_content = await file.read()
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File too large. Maximum size is 10MB"
        )
    
    # Security: Validate file extension
    ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}
    file_extension = Path(file.filename or "image.jpg").suffix.lower()
    if file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    # Security: Validate file type using magic numbers
    if not is_allowed_image_type(file_content):
        raise HTTPException(
            status_code=400,
            detail="Invalid image file. File content does not match declared type."
        )
    
    # Check if user has enough credits
    has_credits, balance = subscription_service.check_credits(user.user_id)
    
    if not has_credits:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail={
                "error": "Quota exceeded",
                "message": "You have used all your available credits.",
                "current_balance": balance.model_dump() if balance else {},
                "upgrade_options": [p.model_dump() for p in subscription_service.get_available_plans()],
                "credit_packs": [p.model_dump() for p in subscription_service.get_available_credit_packs()]
            }
        )
    
    # Save file temporarily
    temp_dir = Path(settings.temp_upload_dir)
    temp_filename = f"{uuid.uuid4()}{file_extension}"
    temp_path = temp_dir / temp_filename
    
    try:
        # Save file
        with open(temp_path, "wb") as buffer:
            buffer.write(file_content)
        
        # Process image through pipeline with injected LLM gateway
        llm_gateway = container.llm_gateway()
        result = process_image(str(temp_path), target_language.value, llm_gateway)
        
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
            raise HTTPException(
                status_code=status.HTTP_402_PAYMENT_REQUIRED,
                detail="Failed to process credits"
            )
        
        # Record usage
        subscription_service.record_usage(
            user_id=user.user_id,
            pages=pages_used,
            operation_type="ocr_translation",
            metadata={
                "target_language": target_language,
                "processing_time_ms": processing_time_ms,
                "file_size_bytes": len(file_content)
            }
        )
        
        return ProcessImageResponse(
            original_text=result.get("raw_text", ""),
            translated_text=translated_text,
            layout_blocks=translated_blocks,
            word_mappings=word_mappings,
            source_language=result.get("source_lang", "unknown"),
            target_language=target_language,
            confidence_score=result.get("confidence", 0.0),
            processing_time_ms=processing_time_ms,
            pages_used=pages_used,
            remaining_credits=updated_balance.total_available if updated_balance else 0
        )
    
    except HTTPException:
        raise
    except Exception as exception:
        # Log to database for monitoring (background task)
        enqueue_background_task(
            log_error_to_database,
            exception=exception,
            endpoint="/api/v1/ocr/process",
            method="POST",
            user_id=user.user_id,
            request_id=getattr(request.state, 'request_id', None),
            status_code=500,
            additional_context={
                "target_language": target_language,
                "file_size": len(file_content) if 'file_content' in locals() else 0,
                "file_extension": file_extension if 'file_extension' in locals() else 'unknown'
            }
        )
        
        # Return generic error
        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing your image. Please try again."
        )
    
    finally:
        # Cleanup temp file
        if temp_path.exists():
            temp_path.unlink()

