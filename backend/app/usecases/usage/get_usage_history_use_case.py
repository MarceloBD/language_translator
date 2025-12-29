"""Get usage history use case."""

from typing import List
from dataclasses import dataclass
from ...models import UsageRecord
from ...repositories import usage_records_repository


@dataclass
class UsageHistoryInput:
    """Input for getting usage history."""
    user_id: str
    limit: int = 50
    offset: int = 0


@dataclass
class UsageHistoryOutput:
    """Output with usage records list and count."""
    records: List[UsageRecord]
    total_count: int


def execute(input: UsageHistoryInput) -> UsageHistoryOutput:
    """
    Get user's translation usage history with pagination.
    
    Args:
        input: UsageHistoryInput with user ID and pagination
        
    Returns:
        UsageHistoryOutput with records and total count
    """
    # Get usage records from repository
    usage_entities, total_count = usage_records_repository.get_usage_records_by_user_id(
        input.user_id,
        limit=input.limit,
        offset=input.offset
    )
    
    # Map domain entities to Pydantic models
    records = []
    for entity in usage_entities:
        records.append(UsageRecord(
            record_id=entity.id,
            pages_used=entity.pages_used,
            source_language=entity.source_language,
            target_language=entity.target_language,
            ocr_quality=entity.ocr_quality,
            translation_confidence=entity.translation_confidence,
            original_text_preview=entity.original_text_preview,
            translated_text_preview=entity.translated_text_preview,
            created_at=entity.created_at
        ))
    
    return UsageHistoryOutput(
        records=records,
        total_count=total_count
    )

