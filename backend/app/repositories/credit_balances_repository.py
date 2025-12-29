"""
Credit balance repository - Data access layer for credit_balances table
"""

from typing import Optional
from ..database import get_supabase_admin
from ..domain import CreditBalance


def get_balance_by_user_id(user_id: str) -> Optional[CreditBalance]:
    """
    Get credit balance by user ID.
    
    Args:
        user_id: User UUID
        
    Returns:
        CreditBalance entity or None
    """
    supabase = get_supabase_admin()
    response = supabase.table("credit_balances").select("*").eq("user_id", user_id).single().execute()
    
    if not response.data:
        return None
    
    return CreditBalance.from_dict(response.data)


def create_balance(user_id: str, monthly_quota: int = 5, monthly_used: int = 0, bonus_credits: int = 0) -> Optional[CreditBalance]:
    """
    Create a new credit balance.
    
    Args:
        user_id: User UUID
        monthly_quota: Monthly page quota
        monthly_used: Pages used this month
        bonus_credits: Additional purchased credits
        
    Returns:
        Created CreditBalance entity
    """
    supabase = get_supabase_admin()
    response = supabase.table("credit_balances").insert({
        "user_id": user_id,
        "monthly_quota": monthly_quota,
        "monthly_used": monthly_used,
        "bonus_credits": bonus_credits
    }).execute()
    
    if not response.data:
        return None
    
    return CreditBalance.from_dict(response.data[0])


def update_balance(balance: CreditBalance) -> Optional[CreditBalance]:
    """
    Update credit balance entity in database.
    
    Args:
        balance: CreditBalance entity to update
        
    Returns:
        Updated CreditBalance entity
    """
    supabase = get_supabase_admin()
    
    # Convert entity to dict for update
    update_data = {
        "monthly_quota": balance.monthly_quota,
        "monthly_used": balance.monthly_used,
        "bonus_credits": balance.bonus_credits,
        "total_lifetime_pages": balance.total_lifetime_pages,
        "monthly_reset_at": balance.monthly_reset_at,
    }
    
    response = supabase.table("credit_balances").update(update_data).eq("user_id", balance.user_id).execute()
    
    if not response.data:
        return None
    
    return CreditBalance.from_dict(response.data[0])


def increment_monthly_used(user_id: str, pages: int) -> Optional[CreditBalance]:
    """
    Increment monthly usage.
    
    Args:
        user_id: User UUID
        pages: Number of pages to add to monthly_used
        
    Returns:
        Updated CreditBalance entity
    """
    current = get_balance_by_user_id(user_id)
    if not current:
        return None
    
    return update_balance(
        user_id,
        monthly_used=current.monthly_used + pages
    )


def decrement_bonus_credits(user_id: str, pages: int) -> Optional[CreditBalance]:
    """
    Decrement bonus credits.
    
    Args:
        user_id: User UUID
        pages: Number of pages to subtract from bonus_credits
        
    Returns:
        Updated CreditBalance entity
    """
    current = get_balance_by_user_id(user_id)
    if not current:
        return None
    
    return update_balance(
        user_id,
        bonus_credits=max(0, current.bonus_credits - pages)
    )


def reset_monthly_usage(user_id: str) -> Optional[CreditBalance]:
    """
    Reset monthly usage to zero.
    
    Args:
        user_id: User UUID
        
    Returns:
        Updated CreditBalance entity
    """
    return update_balance(user_id, monthly_used=0)


def delete_balance(user_id: str) -> bool:
    """
    Delete a credit balance.
    
    Args:
        user_id: User UUID
        
    Returns:
        True if successful
    """
    supabase = get_supabase_admin()
    try:
        supabase.table("credit_balances").delete().eq("user_id", user_id).execute()
        return True
    except Exception:
        return False


def consume_credits_atomic(user_id: str, pages: int) -> bool:
    """
    Atomically consume credits using database function.
    
    This calls the Supabase RPC function `consume_credits` which handles
    the atomic deduction of credits from either monthly quota or bonus credits.
    
    Args:
        user_id: User UUID
        pages: Number of pages to consume
        
    Returns:
        True if credits were successfully consumed, False if insufficient credits
    """
    supabase = get_supabase_admin()
    try:
        response = supabase.rpc("consume_credits", {
            "p_user_id": user_id,
            "p_pages": pages
        }).execute()
        return response.data if response.data is not None else False
    except Exception:
        return False

