"""
Credit transaction repository - Data access layer for credit_transactions table
"""

from typing import Optional, List, Tuple
from ..database import get_supabase_admin
from ..domain import CreditTransaction


def create_transaction(
    user_id: str,
    transaction_type: str,
    pages: int,
    description: str,
    amount_cents: Optional[int] = None,
    stripe_payment_intent_id: Optional[str] = None
) -> Optional[CreditTransaction]:
    """
    Create a new credit transaction.
    
    Args:
        user_id: User UUID
        transaction_type: Type of transaction
        pages: Number of pages (negative for usage)
        description: Transaction description
        amount_cents: Amount in cents if payment
        stripe_payment_intent_id: Stripe payment intent ID
        
    Returns:
        Created CreditTransaction entity
    """
    supabase = get_supabase_admin()
    response = supabase.table("credit_transactions").insert({
        "user_id": user_id,
        "transaction_type": transaction_type,
        "pages": pages,
        "amount_cents": amount_cents,
        "stripe_payment_intent_id": stripe_payment_intent_id,
        "description": description
    }).execute()
    
    if not response.data:
        return None
    
    return CreditTransaction.from_dict(response.data[0])


def get_transactions_by_user_id(
    user_id: str,
    limit: int = 50,
    offset: int = 0
) -> Tuple[List[CreditTransaction], int]:
    """
    Get transactions for a user with pagination.
    
    Args:
        user_id: User UUID
        limit: Maximum number of records
        offset: Offset for pagination
        
    Returns:
        Tuple of (list of CreditTransaction entities, total count)
    """
    supabase = get_supabase_admin()
    response = supabase.table("credit_transactions")\
        .select("*", count="exact")\
        .eq("user_id", user_id)\
        .order("created_at", desc=True)\
        .range(offset, offset + limit - 1)\
        .execute()
    
    transactions = [CreditTransaction.from_dict(record) for record in (response.data or [])]
    return transactions, response.count or 0


def get_transaction_by_id(transaction_id: str) -> Optional[CreditTransaction]:
    """
    Get transaction by ID.
    
    Args:
        transaction_id: Transaction UUID
        
    Returns:
        CreditTransaction entity or None
    """
    supabase = get_supabase_admin()
    response = supabase.table("credit_transactions").select("*").eq("id", transaction_id).single().execute()
    
    if not response.data:
        return None
    
    return CreditTransaction.from_dict(response.data)


def delete_transactions_by_user_id(user_id: str) -> bool:
    """
    Delete all transactions for a user.
    
    Args:
        user_id: User UUID
        
    Returns:
        True if successful
    """
    supabase = get_supabase_admin()
    try:
        supabase.table("credit_transactions").delete().eq("user_id", user_id).execute()
        return True
    except Exception:
        return False

