"""
Usage tracking routes.
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query

from ..auth import CurrentUser
from ..models import (
    UsageHistoryResponse,
    UsageRecord,
    UsageStatsResponse,
)
from ..database import get_supabase_admin

router = APIRouter(prefix="/api/usage", tags=["Usage"])


@router.get("/history", response_model=UsageHistoryResponse)
async def get_usage_history(
    user: CurrentUser,
    limit: int = Query(default=50, le=100, description="Number of records to return"),
    offset: int = Query(default=0, ge=0, description="Offset for pagination")
):
    """
    Get the user's translation usage history.
    """
    supabase = get_supabase_admin()
    
    # Get usage records
    response = supabase.table("usage_records")\
        .select("*", count="exact")\
        .eq("user_id", user.user_id)\
        .order("created_at", desc=True)\
        .range(offset, offset + limit - 1)\
        .execute()
    
    records = []
    for record in response.data or []:
        records.append(UsageRecord(
            record_id=record["id"],
            pages_used=record["pages_used"],
            source_language=record.get("source_language"),
            target_language=record.get("target_language"),
            ocr_quality=record.get("ocr_quality"),
            translation_confidence=record.get("translation_confidence"),
            original_text_preview=record.get("original_text_preview"),
            translated_text_preview=record.get("translated_text_preview"),
            created_at=record["created_at"]
        ))
    
    return UsageHistoryResponse(
        records=records,
        total_count=response.count or 0
    )


@router.get("/stats", response_model=UsageStatsResponse)
async def get_usage_stats(user: CurrentUser):
    """
    Get summary statistics of the user's usage.
    """
    supabase = get_supabase_admin()
    
    # Get credit balance for monthly stats
    balance_response = supabase.table("credit_balances")\
        .select("monthly_used, total_lifetime_pages")\
        .eq("user_id", user.user_id)\
        .single()\
        .execute()
    
    balance = balance_response.data or {"monthly_used": 0, "total_lifetime_pages": 0}
    
    # Get total translation count
    count_response = supabase.table("usage_records")\
        .select("id", count="exact")\
        .eq("user_id", user.user_id)\
        .execute()
    
    total_translations = count_response.count or 0
    
    # Get most used target language
    language_response = supabase.table("usage_records")\
        .select("target_language")\
        .eq("user_id", user.user_id)\
        .not_.is_("target_language", "null")\
        .execute()
    
    most_used_language = None
    if language_response.data:
        # Count language occurrences
        language_counts: dict[str, int] = {}
        for record in language_response.data:
            lang = record.get("target_language")
            if lang:
                language_counts[lang] = language_counts.get(lang, 0) + 1
        
        if language_counts:
            most_used_language = max(language_counts, key=language_counts.get)
    
    # Get average OCR quality
    quality_response = supabase.table("usage_records")\
        .select("ocr_quality")\
        .eq("user_id", user.user_id)\
        .not_.is_("ocr_quality", "null")\
        .execute()
    
    average_quality = None
    if quality_response.data:
        qualities = [r["ocr_quality"] for r in quality_response.data if r.get("ocr_quality") is not None]
        if qualities:
            average_quality = sum(qualities) / len(qualities)
    
    return UsageStatsResponse(
        total_pages_this_month=balance["monthly_used"],
        total_pages_lifetime=balance["total_lifetime_pages"],
        total_translations=total_translations,
        most_used_target_language=most_used_language,
        average_ocr_quality=average_quality
    )

