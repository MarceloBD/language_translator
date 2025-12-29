"""Check user credits use case."""

from typing import Tuple
from ...models import CreditBalance
from .get_credit_balance_use_case import execute as get_credit_balance


def execute(user_id: str, pages_needed: int = 1) -> Tuple[bool, CreditBalance]:
    """
    Check if user has enough credits for an operation.
    
    Args:
        user_id: The user's UUID
        pages_needed: Number of pages required
        
    Returns:
        Tuple of (has_enough, current_balance)
    """
    balance = get_credit_balance(user_id)
    has_enough = balance.total_available >= pages_needed
    return has_enough, balance

