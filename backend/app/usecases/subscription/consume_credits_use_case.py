"""Consume credits use case."""

from typing import Tuple
from ...repositories import credit_balances_repository
from ...models import CreditBalance
from .get_credit_balance_use_case import execute as get_credit_balance


def execute(user_id: str, pages: int = 1) -> Tuple[bool, CreditBalance]:
    """
    Consume credits for a translation.
    Uses repository's atomic operation.
    
    Args:
        user_id: The user's UUID
        pages: Number of pages to consume
        
    Returns:
        Tuple of (success, updated_balance)
    """
    # Use repository's atomic consume method
    success = credit_balances_repository.consume_credits_atomic(user_id, pages)
    
    # Get updated balance
    balance = get_credit_balance(user_id)
    
    return success, balance

