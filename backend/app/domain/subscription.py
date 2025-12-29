"""Subscription domain entity."""

from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class Subscription:
    """Subscription entity with domain logic."""
    id: str
    user_id: str
    tier: str  # 'free', 'basic', 'pro'
    status: str  # 'active', 'canceled', 'past_due', 'trialing'
    stripe_customer_id: Optional[str] = None
    stripe_subscription_id: Optional[str] = None
    current_period_start: Optional[datetime] = None
    current_period_end: Optional[datetime] = None
    cancel_at_period_end: bool = False
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def update_tier(
        self,
        tier: str,
        stripe_customer_id: Optional[str] = None,
        stripe_subscription_id: Optional[str] = None,
        period_start: Optional[datetime] = None,
        period_end: Optional[datetime] = None
    ) -> None:
        """
        Update subscription tier with validation.
        
        Domain logic: Validates tier is allowed.
        """
        allowed_tiers = ['free', 'basic', 'pro']
        if tier not in allowed_tiers:
            raise ValueError(f"Invalid tier: {tier}. Must be one of {allowed_tiers}")
        
        self.tier = tier
        self.status = 'active'
        
        if stripe_customer_id:
            self.stripe_customer_id = stripe_customer_id
        if stripe_subscription_id:
            self.stripe_subscription_id = stripe_subscription_id
        if period_start:
            self.current_period_start = period_start
        if period_end:
            self.current_period_end = period_end
    
    def cancel(self, immediately: bool = False) -> None:
        """
        Cancel subscription with domain logic.
        
        Domain logic: Handles immediate vs period-end cancellation.
        """
        if immediately:
            self.status = 'canceled'
            self.stripe_subscription_id = None
        else:
            self.cancel_at_period_end = True
    
    def update_status(
        self,
        status: str,
        period_start: Optional[datetime] = None,
        period_end: Optional[datetime] = None,
        cancel_at_period_end: Optional[bool] = None
    ) -> None:
        """
        Update subscription status.
        
        Domain logic: Validates status is allowed.
        """
        allowed_statuses = ['active', 'canceled', 'past_due', 'trialing']
        if status not in allowed_statuses:
            raise ValueError(f"Invalid status: {status}. Must be one of {allowed_statuses}")
        
        self.status = status
        
        if period_start is not None:
            self.current_period_start = period_start
        if period_end is not None:
            self.current_period_end = period_end
        if cancel_at_period_end is not None:
            self.cancel_at_period_end = cancel_at_period_end
    
    @classmethod
    def from_dict(cls, data: dict) -> "Subscription":
        """Create Subscription from database record."""
        return cls(
            id=data["id"],
            user_id=data["user_id"],
            tier=data["tier"],
            status=data["status"],
            stripe_customer_id=data.get("stripe_customer_id"),
            stripe_subscription_id=data.get("stripe_subscription_id"),
            current_period_start=data.get("current_period_start"),
            current_period_end=data.get("current_period_end"),
            cancel_at_period_end=data.get("cancel_at_period_end", False),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at")
        )

