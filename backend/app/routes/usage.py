"""
Usage tracking routes - Pure presentation layer with DI.
"""

from fastapi import APIRouter, Depends, Query

from ..auth import CurrentUser
from ..auth_config import AUTH_REQUIRED
from ..models import (
    UsageHistoryResponse,
    UsageStatsResponse,
)
from ..dependencies import (
    GetUsageHistoryUseCase,
    GetUsageStatsUseCase,
)

# All routes in this router require authentication by default
router = APIRouter(
    prefix="/api/usage",
    tags=["Usage"],
    dependencies=AUTH_REQUIRED
)


@router.get("/history", response_model=UsageHistoryResponse)
async def get_usage_history(
    user: CurrentUser,
    limit: int = Query(default=50, le=100, description="Number of records to return"),
    offset: int = Query(default=0, ge=0, description="Offset for pagination"),
    get_history_uc: GetUsageHistoryUseCase,
):
    """
    Get the user's translation usage history.
    
    Pure presentation layer - use case injected via DI.
    """
    from ..usecases.usage.get_usage_history_use_case import UsageHistoryInput
    
    result = get_history_uc(UsageHistoryInput(
        user_id=user.user_id,
        limit=limit,
        offset=offset
    ))
    
    return UsageHistoryResponse(
        records=result.records,
        total_count=result.total_count
    )


@router.get("/stats", response_model=UsageStatsResponse)
async def get_usage_stats(
    user: CurrentUser,
    get_stats_uc: GetUsageStatsUseCase,
):
    """
    Get summary statistics of the user's usage.
    
    Pure presentation layer - use case injected via DI.
    """
    from ..usecases.usage.get_usage_stats_use_case import UsageStatsInput
    
    result = get_stats_uc(UsageStatsInput(user_id=user.user_id))
    
    return UsageStatsResponse(
        total_pages_this_month=result.total_pages_this_month,
        total_pages_lifetime=result.total_pages_lifetime,
        total_translations=result.total_translations,
        most_used_target_language=result.most_used_target_language,
        average_ocr_quality=result.average_ocr_quality
    )

