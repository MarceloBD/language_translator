"""Get user stats use case."""

from ...repositories import (
    subscriptions_repository,
    credit_balances_repository,
    usage_records_repository
)
from ...models import UserStats


def execute(user_id: str) -> UserStats:
    """
    Get user usage statistics.
    
    Args:
        user_id: The user's UUID
        
    Returns:
        UserStats with usage information
    """
    # Get credit balance
    balance = credit_balances_repository.get_balance_by_user_id(user_id)
    
    # Default values if no balance found
    monthly_quota = 5
    monthly_used = 0
    bonus_credits = 0
    total_lifetime_pages = 0
    
    if balance:
        monthly_quota = balance.monthly_quota
        monthly_used = balance.monthly_used
        bonus_credits = balance.bonus_credits
        total_lifetime_pages = balance.total_lifetime_pages
    
    # Get subscription
    subscription = subscriptions_repository.get_subscription_by_user_id(user_id)
    
    # Default values if no subscription found
    tier = "free"
    status = "active"
    
    if subscription:
        tier = subscription.tier
        status = subscription.status
    
    # Get total translation count
    recent_translations = usage_records_repository.count_usage_records_by_user_id(user_id)
    
    return UserStats(
        subscription_tier=tier,
        subscription_status=status,
        monthly_quota=monthly_quota,
        monthly_used=monthly_used,
        bonus_credits=bonus_credits,
        total_available=max(0, monthly_quota - monthly_used) + bonus_credits,
        total_lifetime_pages=total_lifetime_pages,
        recent_translations=recent_translations
    )

