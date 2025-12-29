"""Usage record repository interface."""

from typing import Protocol, List, Tuple, Optional
from ..usage_record import UsageRecord


class UsageRecordRepositoryInterface(Protocol):
    """Repository interface for UsageRecord aggregate."""
    
    def get_usage_records_by_user_id(
        self,
        user_id: str,
        limit: int = 50,
        offset: int = 0
    ) -> Tuple[List[UsageRecord], int]:
        """Get usage records for user with pagination."""
        ...
    
    def create_usage_record(
        self,
        user_id: str,
        pages_used: int,
        source_language: Optional[str],
        target_language: Optional[str],
        ocr_quality: Optional[float],
        translation_confidence: Optional[float],
        original_text_preview: Optional[str],
        translated_text_preview: Optional[str]
    ) -> UsageRecord:
        """Create new usage record."""
        ...
    
    def count_usage_records_by_user_id(self, user_id: str) -> int:
        """Count total usage records for user."""
        ...
    
    def get_usage_records_with_target_language(self, user_id: str) -> List[UsageRecord]:
        """Get usage records with target language for stats."""
        ...
    
    def get_usage_records_with_quality(self, user_id: str) -> List[UsageRecord]:
        """Get usage records with quality scores for stats."""
        ...

