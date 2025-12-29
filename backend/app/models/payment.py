"""Payment related models."""

from typing import List, Optional
from pydantic import BaseModel, Field

from .enums import SubscriptionTier
from .subscription import SubscriptionPlan
from .credit import CreditBalance, CreditPack


class CheckoutRequest(BaseModel):
    """
    Request to create checkout session.
    
    Note: Business rule validation (mutual exclusivity of plan/credit_pack)
    is handled in the use case layer, not here. This model only validates
    input format and types.
    """
    plan: Optional[SubscriptionTier] = Field(None, description="Plan to subscribe to")
    credit_pack: Optional[str] = Field(
        None,
        min_length=1,
        max_length=50,
        description="Credit pack to purchase"
    )


class CheckoutResponse(BaseModel):
    """Response with checkout URL."""
    checkout_url: str = Field(..., description="Stripe checkout URL")
    session_id: str = Field(..., description="Stripe session ID")


class PortalResponse(BaseModel):
    """Response with customer portal URL."""
    portal_url: str = Field(..., description="Stripe customer portal URL")


class QuotaExceededResponse(BaseModel):
    """Response when quota is exceeded."""
    error: str = Field(default="Quota exceeded")
    message: str = Field(..., description="Human-readable message")
    current_balance: CreditBalance = Field(..., description="Current credit balance")
    upgrade_options: List[SubscriptionPlan] = Field(..., description="Available upgrades")
    credit_packs: List[CreditPack] = Field(..., description="Available credit packs")

