"""Usage tracking related models."""

from typing import List, Optional
from pydantic import BaseModel, Field


class UsageRecord(BaseModel):
    """Single usage record."""
    record_id: str = Field(..., description="Record UUID")
    pages_used: int = Field(..., description="Pages consumed")
    source_language: Optional[str] = Field(None, description="Source language")
    target_language: Optional[str] = Field(None, description="Target language")
    ocr_quality: Optional[float] = Field(None, description="OCR quality score")
    translation_confidence: Optional[float] = Field(None, description="Translation confidence")
    original_text_preview: Optional[str] = Field(None, description="First 500 chars of original")
    translated_text_preview: Optional[str] = Field(None, description="First 500 chars of translation")
    created_at: str = Field(..., description="Usage timestamp")


class UsageHistoryResponse(BaseModel):
    """Response with usage history."""
    records: List[UsageRecord] = Field(..., description="Usage records")
    total_count: int = Field(..., description="Total number of records")


class UsageStatsResponse(BaseModel):
    """Usage statistics summary."""
    total_pages_this_month: int = Field(..., description="Pages used this month")
    total_pages_lifetime: int = Field(..., description="Total pages ever")
    total_translations: int = Field(..., description="Number of translations")
    most_used_target_language: Optional[str] = Field(None, description="Most common target")
    average_ocr_quality: Optional[float] = Field(None, description="Average OCR quality")

