"""
Usage record repository - Data access layer for usage_records table
"""

from typing import Optional, List, Tuple
from ..database import get_supabase_admin
from ..domain import UsageRecord


def create_usage_record(
    user_id: str,
    pages_used: int,
    source_language: Optional[str] = None,
    target_language: Optional[str] = None,
    ocr_quality: Optional[float] = None,
    translation_confidence: Optional[float] = None,
    original_text_preview: Optional[str] = None,
    translated_text_preview: Optional[str] = None,
    character_count: Optional[int] = None,
    processing_time_ms: Optional[int] = None
) -> Optional[UsageRecord]:
    """
    Create a new usage record.
    
    Args:
        user_id: User UUID
        pages_used: Number of pages consumed
        source_language: Detected source language
        target_language: Target translation language
        ocr_quality: OCR quality score
        translation_confidence: Translation confidence score
        original_text_preview: First 500 chars of original
        translated_text_preview: First 500 chars of translation
        character_count: Total character count
        processing_time_ms: Processing time in milliseconds
        
    Returns:
        Created UsageRecord entity
    """
    supabase = get_supabase_admin()
    response = supabase.table("usage_records").insert({
        "user_id": user_id,
        "pages_used": pages_used,
        "source_language": source_language,
        "target_language": target_language,
        "ocr_quality": ocr_quality,
        "translation_confidence": translation_confidence,
        "original_text_preview": original_text_preview,
        "translated_text_preview": translated_text_preview,
        "character_count": character_count,
        "processing_time_ms": processing_time_ms
    }).execute()
    
    if not response.data:
        return None
    
    return UsageRecord.from_dict(response.data[0])


def get_usage_records_by_user_id(
    user_id: str,
    limit: int = 50,
    offset: int = 0
) -> Tuple[List[UsageRecord], int]:
    """
    Get usage records for a user with pagination.
    
    Args:
        user_id: User UUID
        limit: Maximum number of records
        offset: Offset for pagination
        
    Returns:
        Tuple of (list of UsageRecord entities, total count)
    """
    supabase = get_supabase_admin()
    response = supabase.table("usage_records")\
        .select("*", count="exact")\
        .eq("user_id", user_id)\
        .order("created_at", desc=True)\
        .range(offset, offset + limit - 1)\
        .execute()
    
    records = [UsageRecord.from_dict(record) for record in (response.data or [])]
    return records, response.count or 0


def get_usage_record_by_id(record_id: str) -> Optional[UsageRecord]:
    """
    Get usage record by ID.
    
    Args:
        record_id: Record UUID
        
    Returns:
        UsageRecord entity or None
    """
    supabase = get_supabase_admin()
    response = supabase.table("usage_records").select("*").eq("id", record_id).single().execute()
    
    if not response.data:
        return None
    
    return UsageRecord.from_dict(response.data)


def count_usage_records_by_user_id(user_id: str) -> int:
    """
    Count total usage records for a user.
    
    Args:
        user_id: User UUID
        
    Returns:
        Count of records
    """
    supabase = get_supabase_admin()
    response = supabase.table("usage_records")\
        .select("id", count="exact")\
        .eq("user_id", user_id)\
        .execute()
    
    return response.count or 0


def get_usage_records_with_quality(user_id: str) -> List[UsageRecord]:
    """
    Get all usage records with OCR quality for a user.
    
    Args:
        user_id: User UUID
        
    Returns:
        List of UsageRecord entities with OCR quality
    """
    supabase = get_supabase_admin()
    response = supabase.table("usage_records")\
        .select("*")\
        .eq("user_id", user_id)\
        .not_.is_("ocr_quality", "null")\
        .execute()
    
    return [UsageRecord.from_dict(record) for record in (response.data or [])]


def get_usage_records_with_target_language(user_id: str) -> List[UsageRecord]:
    """
    Get all usage records with target language for a user.
    
    Args:
        user_id: User UUID
        
    Returns:
        List of UsageRecord entities with target language
    """
    supabase = get_supabase_admin()
    response = supabase.table("usage_records")\
        .select("*")\
        .eq("user_id", user_id)\
        .not_.is_("target_language", "null")\
        .execute()
    
    return [UsageRecord.from_dict(record) for record in (response.data or [])]


def delete_usage_records_by_user_id(user_id: str) -> bool:
    """
    Delete all usage records for a user.
    
    Args:
        user_id: User UUID
        
    Returns:
        True if successful
    """
    supabase = get_supabase_admin()
    try:
        supabase.table("usage_records").delete().eq("user_id", user_id).execute()
        return True
    except Exception:
        return False

