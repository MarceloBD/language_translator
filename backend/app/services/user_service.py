"""
User service for profile management and user operations.
"""

from typing import Optional
from datetime import datetime

from ..database import get_supabase_admin
from ..models import UserProfile, UserStats


def get_user_profile(user_id: str) -> Optional[UserProfile]:
    """
    Get user profile by ID.
    
    Args:
        user_id: The user's UUID
        
    Returns:
        UserProfile if found, None otherwise
    """
    supabase = get_supabase_admin()
    
    response = supabase.table("users").select("*").eq("id", user_id).single().execute()
    
    if not response.data:
        return None
    
    data = response.data
    return UserProfile(
        user_id=data["id"],
        email=data["email"],
        full_name=data.get("full_name"),
        avatar_url=data.get("avatar_url"),
        created_at=data["created_at"]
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
    supabase = get_supabase_admin()
    
    update_data = {}
    if full_name is not None:
        update_data["full_name"] = full_name
    if avatar_url is not None:
        update_data["avatar_url"] = avatar_url
    
    if not update_data:
        return get_user_profile(user_id)
    
    response = supabase.table("users").update(update_data).eq("id", user_id).execute()
    
    if not response.data:
        return None
    
    return get_user_profile(user_id)


def get_user_stats(user_id: str) -> UserStats:
    """
    Get user usage statistics.
    
    Args:
        user_id: The user's UUID
        
    Returns:
        UserStats with usage information
    """
    supabase = get_supabase_admin()
    
    # Get credit balance
    balance_response = supabase.table("credit_balances").select("*").eq("user_id", user_id).single().execute()
    
    balance = balance_response.data or {
        "monthly_quota": 5,
        "monthly_used": 0,
        "bonus_credits": 0,
        "total_lifetime_pages": 0
    }
    
    # Get subscription
    sub_response = supabase.table("subscriptions").select("tier, status").eq("user_id", user_id).single().execute()
    
    subscription = sub_response.data or {"tier": "free", "status": "active"}
    
    # Get recent usage count (last 30 days)
    thirty_days_ago = datetime.utcnow().replace(day=1).isoformat()
    usage_response = supabase.table("usage_records").select("id", count="exact").eq("user_id", user_id).gte("created_at", thirty_days_ago).execute()
    
    recent_translations = usage_response.count or 0
    
    return UserStats(
        subscription_tier=subscription["tier"],
        subscription_status=subscription["status"],
        monthly_quota=balance["monthly_quota"],
        monthly_used=balance["monthly_used"],
        bonus_credits=balance["bonus_credits"],
        total_available=max(0, balance["monthly_quota"] - balance["monthly_used"]) + balance["bonus_credits"],
        total_lifetime_pages=balance["total_lifetime_pages"],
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
    supabase = get_supabase_admin()
    
    try:
        # Delete in order of dependencies
        supabase.table("usage_records").delete().eq("user_id", user_id).execute()
        supabase.table("credit_transactions").delete().eq("user_id", user_id).execute()
        supabase.table("credit_balances").delete().eq("user_id", user_id).execute()
        supabase.table("subscriptions").delete().eq("user_id", user_id).execute()
        supabase.table("users").delete().eq("id", user_id).execute()
        
        # Note: This doesn't delete from auth.users - that requires Supabase admin API
        
        return True
    except Exception:
        return False

