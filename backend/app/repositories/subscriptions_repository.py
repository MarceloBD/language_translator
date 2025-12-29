"""
Subscription repository - Data access layer for subscriptions table
"""

from typing import Optional
from ..database import get_supabase_admin
from ..domain import Subscription


def get_subscription_by_user_id(user_id: str) -> Optional[Subscription]:
    """
    Get subscription by user ID.
    
    Args:
        user_id: User UUID
        
    Returns:
        Subscription entity or None
    """
    supabase = get_supabase_admin()
    response = supabase.table("subscriptions").select("*").eq("user_id", user_id).single().execute()
    
    if not response.data:
        return None
    
    return Subscription.from_dict(response.data)


def get_subscription_by_stripe_subscription_id(stripe_subscription_id: str) -> Optional[Subscription]:
    """
    Get subscription by Stripe subscription ID.
    
    Args:
        stripe_subscription_id: Stripe subscription ID
        
    Returns:
        Subscription entity or None
    """
    supabase = get_supabase_admin()
    response = supabase.table("subscriptions").select("*").eq("stripe_subscription_id", stripe_subscription_id).single().execute()
    
    if not response.data:
        return None
    
    return Subscription.from_dict(response.data)


def create_subscription(user_id: str, tier: str = "free", status: str = "active") -> Optional[Subscription]:
    """
    Create a new subscription.
    
    Args:
        user_id: User UUID
        tier: Subscription tier
        status: Subscription status
        
    Returns:
        Created Subscription entity
    """
    supabase = get_supabase_admin()
    response = supabase.table("subscriptions").insert({
        "user_id": user_id,
        "tier": tier,
        "status": status
    }).execute()
    
    if not response.data:
        return None
    
    return Subscription.from_dict(response.data[0])


def update_subscription(subscription: Subscription) -> Optional[Subscription]:
    """
    Update subscription entity in database.
    
    Args:
        subscription: Subscription entity to update
        
    Returns:
        Updated Subscription entity
    """
    supabase = get_supabase_admin()
    
    # Convert entity to dict for update
    update_data = {
        "tier": subscription.tier,
        "status": subscription.status,
        "stripe_customer_id": subscription.stripe_customer_id,
        "stripe_subscription_id": subscription.stripe_subscription_id,
        "current_period_start": subscription.current_period_start,
        "current_period_end": subscription.current_period_end,
        "cancel_at_period_end": subscription.cancel_at_period_end,
    }
    
    response = supabase.table("subscriptions").update(update_data).eq("user_id", subscription.user_id).execute()
    
    if not response.data:
        return None
    
    return Subscription.from_dict(response.data[0])


def update_subscription_by_stripe_id(stripe_subscription_id: str, **kwargs) -> Optional[Subscription]:
    """
    Update subscription by Stripe subscription ID.
    
    Args:
        stripe_subscription_id: Stripe subscription ID
        **kwargs: Fields to update
        
    Returns:
        Updated Subscription entity
    """
    supabase = get_supabase_admin()
    response = supabase.table("subscriptions").update(kwargs).eq("stripe_subscription_id", stripe_subscription_id).execute()
    
    if not response.data:
        return None
    
    return Subscription.from_dict(response.data[0])


def delete_subscription(user_id: str) -> bool:
    """
    Delete a subscription.
    
    Args:
        user_id: User UUID
        
    Returns:
        True if successful
    """
    supabase = get_supabase_admin()
    try:
        supabase.table("subscriptions").delete().eq("user_id", user_id).execute()
        return True
    except Exception:
        return False

