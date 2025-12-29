"""Get subscription use case."""

from typing import Optional
from ...repositories import subscriptions_repository
from ...models import SubscriptionTier, SubscriptionStatus, SubscriptionInfo


def execute(user_id: str) -> Optional[SubscriptionInfo]:
    """
    Get user's subscription information.
    
    Args:
        user_id: The user's UUID
        
    Returns:
        SubscriptionInfo if found
    """
    subscription = subscriptions_repository.get_subscription_by_user_id(user_id)
    
    if not subscription:
        return None
    
    return SubscriptionInfo(
        tier=SubscriptionTier(subscription.tier),
        status=SubscriptionStatus(subscription.status),
        stripe_customer_id=subscription.stripe_customer_id,
        current_period_start=subscription.current_period_start,
        current_period_end=subscription.current_period_end,
        cancel_at_period_end=subscription.cancel_at_period_end
    )

