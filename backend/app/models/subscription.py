"""Subscription related models."""

from typing import List, Optional
from pydantic import BaseModel, Field

from .enums import SubscriptionTier, SubscriptionStatus


class SubscriptionPlan(BaseModel):
    """Subscription plan details."""
    tier: SubscriptionTier = Field(..., description="Plan tier")
    name: str = Field(..., min_length=1, max_length=50, description="Plan display name")
    monthly_pages: int = Field(..., ge=0, le=1000000, description="Monthly page quota")
    price_cents: int = Field(..., ge=0, le=10000000, description="Monthly price in cents")
    price_display: str = Field(..., min_length=1, max_length=20, description="Formatted price string")
    features: List[str] = Field(default_factory=list, description="Plan features")


class PlansResponse(BaseModel):
    """Response with available plans."""
    plans: List[SubscriptionPlan] = Field(..., description="Available subscription plans")


class SubscriptionInfo(BaseModel):
    """User's subscription information."""
    tier: SubscriptionTier = Field(..., description="Current tier")
    status: SubscriptionStatus = Field(..., description="Subscription status")
    stripe_customer_id: Optional[str] = Field(None, description="Stripe customer ID")
    current_period_start: Optional[str] = Field(None, description="Period start date")
    current_period_end: Optional[str] = Field(None, description="Period end date")
    cancel_at_period_end: bool = Field(default=False, description="Will cancel at period end")


class SubscriptionResponse(BaseModel):
    """Full subscription response with balance."""
    subscription: SubscriptionInfo = Field(..., description="Subscription details")
    balance: "CreditBalance" = Field(..., description="Credit balance")


# Import CreditBalance for forward reference
from .credit import CreditBalance

# Update forward references
SubscriptionResponse.model_rebuild()

