"""Record usage use case."""

from typing import Optional
from ...repositories import usage_records_repository


def execute(
    user_id: str,
    pages_used: int,
    source_language: Optional[str] = None,
    target_language: Optional[str] = None,
    ocr_quality: Optional[float] = None,
    translation_confidence: Optional[float] = None,
    original_text: Optional[str] = None,
    translated_text: Optional[str] = None,
    processing_time_ms: Optional[int] = None
) -> bool:
    """
    Record a usage event.
    
    Args:
        user_id: The user's UUID
        pages_used: Number of pages consumed
        source_language: Detected source language
        target_language: Target translation language
        ocr_quality: OCR quality score
        translation_confidence: Translation confidence score
        original_text: Full original text (will be truncated)
        translated_text: Full translated text (will be truncated)
        processing_time_ms: Processing time in milliseconds
        
    Returns:
        True if recorded successfully
    """
    # Truncate text previews
    original_preview = original_text[:500] if original_text else None
    translated_preview = translated_text[:500] if translated_text else None
    
    try:
        usage_records_repository.create_usage_record(
            user_id=user_id,
            pages_used=pages_used,
            source_language=source_language,
            target_language=target_language,
            ocr_quality=ocr_quality,
            translation_confidence=translation_confidence,
            original_text_preview=original_preview,
            translated_text_preview=translated_preview,
            character_count=len(original_text) if original_text else None,
            processing_time_ms=processing_time_ms
        )
        return True
    except Exception:
        return False

