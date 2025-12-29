"""Get usage statistics use case."""

from typing import Optional
from dataclasses import dataclass
from ...repositories import usage_records_repository, credit_balances_repository


@dataclass
class UsageStatsInput:
    """Input for getting usage stats."""
    user_id: str


@dataclass
class UsageStatsOutput:
    """Output with usage statistics."""
    total_pages_this_month: int
    total_pages_lifetime: int
    total_translations: int
    most_used_target_language: Optional[str]
    average_ocr_quality: Optional[float]


def execute(input: UsageStatsInput) -> UsageStatsOutput:
    """
    Get summary statistics of user's usage.
    
    Args:
        input: UsageStatsInput with user ID
        
    Returns:
        UsageStatsOutput with statistics
    """
    # Get credit balance for monthly stats
    balance = credit_balances_repository.get_balance_by_user_id(input.user_id)
    monthly_used = balance.monthly_used if balance else 0
    total_lifetime_pages = balance.total_lifetime_pages if balance else 0
    
    # Get total translation count
    total_translations = usage_records_repository.count_usage_records_by_user_id(input.user_id)
    
    # Get most used target language
    language_entities = usage_records_repository.get_usage_records_with_target_language(input.user_id)
    
    most_used_language = None
    if language_entities:
        # Count language occurrences
        language_counts: dict[str, int] = {}
        for entity in language_entities:
            if entity.target_language:
                language_counts[entity.target_language] = language_counts.get(entity.target_language, 0) + 1
        
        if language_counts:
            most_used_language = max(language_counts, key=language_counts.get)
    
    # Get average OCR quality
    quality_entities = usage_records_repository.get_usage_records_with_quality(input.user_id)
    
    average_quality = None
    if quality_entities:
        qualities = [entity.ocr_quality for entity in quality_entities if entity.ocr_quality is not None]
        if qualities:
            average_quality = sum(qualities) / len(qualities)
    
    return UsageStatsOutput(
        total_pages_this_month=monthly_used,
        total_pages_lifetime=total_lifetime_pages,
        total_translations=total_translations,
        most_used_target_language=most_used_language,
        average_ocr_quality=average_quality
    )

