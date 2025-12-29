"""
User service for profile management and user operations.
"""

from typing import Optional
from datetime import datetime

from ..repositories import (
    users_repository,
    subscriptions_repository,
    credit_balances_repository,
    usage_records_repository,
    credit_transactions_repository
)
from ..models import UserProfile, UserStats


def get_user_profile(user_id: str) -> Optional[UserProfile]:
    """
    Get user profile by ID.
    
    Args:
        user_id: The user's UUID
        
    Returns:
        UserProfile if found, None otherwise
    """
    user_entity = users_repository.get_user_by_id(user_id)
    
    if not user_entity:
        return None
    
    return UserProfile(
        user_id=user_entity.id,
        email=user_entity.email,
        full_name=user_entity.full_name,
        avatar_url=user_entity.avatar_url,
        created_at=user_entity.created_at
    )


def update_user_profile(
    user_id: str,
    full_name: Optional[str] = None,
    avatar_url: Optional[str] = None
) -> Optional[UserProfile]:
    """
    Update user profile.
    
    Args:
        user_id: The user's UUID
        full_name: New display name
        avatar_url: New avatar URL
        
    Returns:
        Updated UserProfile if successful
    """
    update_data = {}
    if full_name is not None:
        update_data["full_name"] = full_name
    if avatar_url is not None:
        update_data["avatar_url"] = avatar_url
    
    if not update_data:
        return get_user_profile(user_id)
    
    users_repository.update_user(user_id, **update_data)
    return get_user_profile(user_id)


def get_user_stats(user_id: str) -> UserStats:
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


def delete_user_account(user_id: str) -> bool:
    """
    Delete user account and all associated data.
    Note: This should be called carefully, typically with confirmation.
    
    Args:
        user_id: The user's UUID
        
    Returns:
        True if successful
    """
    try:
        # Delete in order of dependencies
        usage_records_repository.delete_usage_records_by_user_id(user_id)
        credit_transactions_repository.delete_transactions_by_user_id(user_id)
        credit_balances_repository.delete_balance(user_id)
        subscriptions_repository.delete_subscription(user_id)
        users_repository.delete_user(user_id)
        
        # Note: This doesn't delete from auth.users - that requires Supabase admin API
        
        return True
    except Exception:
        return False

