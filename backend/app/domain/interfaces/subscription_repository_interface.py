"""Subscription repository interface."""

from typing import Protocol, Optional
from ..subscription import Subscription


class SubscriptionRepositoryInterface(Protocol):
    """Repository interface for Subscription aggregate."""
    
    def get_subscription_by_user_id(self, user_id: str) -> Optional[Subscription]:
        """Get subscription by user ID."""
        ...
    
    def get_subscription_by_stripe_id(self, stripe_subscription_id: str) -> Optional[Subscription]:
        """Get subscription by Stripe subscription ID."""
        ...
    
    def create_subscription(self, user_id: str, tier: str) -> Optional[Subscription]:
        """Create new subscription."""
        ...
    
    def update_subscription(self, subscription: Subscription) -> Optional[Subscription]:
        """Update subscription with domain entity."""
        ...
    
    def update_subscription_by_stripe_id(self, subscription: Subscription) -> Optional[Subscription]:
        """Update subscription by Stripe ID with domain entity."""
        ...
    
    def delete_subscription(self, user_id: str) -> bool:
        """Delete subscription."""
        ...

