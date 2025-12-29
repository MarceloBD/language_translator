"""
Get subscription with balance use case.

This use case combines subscription and balance retrieval into a single operation.
"""

from typing import Optional
from dataclasses import dataclass
from ...models import UserSubscription, CreditBalance


@dataclass
class SubscriptionWithBalanceOutput:
    """Combined subscription and balance output."""
    subscription: Optional[UserSubscription]
    balance: CreditBalance


def execute(user_id: str) -> SubscriptionWithBalanceOutput:
    """
    Get user's subscription and credit balance together.
    
    This is a query use case that combines two related queries
    into a single operation for the presentation layer.
    
    Args:
        user_id: The user's UUID
        
    Returns:
        SubscriptionWithBalanceOutput with subscription and balance
        
    Raises:
        ValueError: If subscription not found
    """
    # Import here to avoid circular dependency
    from . import get_subscription_use_case, get_credit_balance_use_case
    
    # Get subscription
    subscription = get_subscription_use_case.execute(user_id)
    
    # Business rule: User must have a subscription
    if not subscription:
        raise ValueError("Subscription not found")
    
    # Get balance
    balance = get_credit_balance_use_case.execute(user_id)
    
    return SubscriptionWithBalanceOutput(
        subscription=subscription,
        balance=balance
    )

