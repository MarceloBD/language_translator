"""
Create subscription checkout with URL building use case.

This use case encapsulates the business logic for creating a checkout,
including validation and URL building.
"""

from typing import Optional
from dataclasses import dataclass
from ...models.enums import SubscriptionTier
from ...config import get_settings


@dataclass
class CreateCheckoutInput:
    """Input for creating a checkout session."""
    user_id: str
    email: str
    tier: Optional[SubscriptionTier]


@dataclass
class CreateCheckoutOutput:
    """Output from creating a checkout session."""
    checkout_url: str
    session_id: str


def execute(input: CreateCheckoutInput) -> CreateCheckoutOutput:
    """
    Create a subscription checkout session with proper validation.
    
    Business rules:
    - Plan must be provided
    - Cannot checkout for FREE tier
    - URLs are built from configuration
    
    Args:
        input: CreateCheckoutInput with user data and tier
        
    Returns:
        CreateCheckoutOutput with checkout URL and session ID
        
    Raises:
        ValueError: If business rules are violated
    """
    # Import here to avoid circular dependency
    from . import create_subscription_checkout_use_case
    
    # Business rule: Plan is required
    if not input.tier:
        raise ValueError("Plan is required for subscription checkout")
    
    # Business rule: Cannot checkout for free plan
    if input.tier == SubscriptionTier.FREE:
        raise ValueError("Cannot checkout for free plan")
    
    # Get configuration
    settings = get_settings()
    
    # Build URLs from configuration
    success_url = f"{settings.frontend_url}/subscription/success"
    cancel_url = f"{settings.frontend_url}/subscription/plans"
    
    # Delegate to actual checkout use case
    result = create_subscription_checkout_use_case.execute(
        user_id=input.user_id,
        email=input.email,
        tier=input.tier,
        success_url=success_url,
        cancel_url=cancel_url
    )
    
    return CreateCheckoutOutput(
        checkout_url=result["checkout_url"],
        session_id=result["session_id"]
    )

