"""Usage record domain entity."""

from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class UsageRecord:
    """Usage record entity."""
    id: str
    user_id: str
    pages_used: int
    source_language: Optional[str] = None
    target_language: Optional[str] = None
    ocr_quality: Optional[float] = None
    translation_confidence: Optional[float] = None
    original_text_preview: Optional[str] = None
    translated_text_preview: Optional[str] = None
    character_count: Optional[int] = None
    processing_time_ms: Optional[int] = None
    created_at: Optional[datetime] = None
    
    @classmethod
    def from_dict(cls, data: dict) -> "UsageRecord":
        """Create UsageRecord from database record."""
        return cls(
            id=data["id"],
            user_id=data["user_id"],
            pages_used=data["pages_used"],
            source_language=data.get("source_language"),
            target_language=data.get("target_language"),
            ocr_quality=data.get("ocr_quality"),
            translation_confidence=data.get("translation_confidence"),
            original_text_preview=data.get("original_text_preview"),
            translated_text_preview=data.get("translated_text_preview"),
            character_count=data.get("character_count"),
            processing_time_ms=data.get("processing_time_ms"),
            created_at=data.get("created_at")
        )

