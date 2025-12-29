"""
Create credit purchase with validation use case.

This use case encapsulates validation and URL building for credit purchases.
"""

from typing import Optional
from dataclasses import dataclass
from ...config import get_settings


@dataclass
class CreateCreditPurchaseInput:
    """Input for creating a credit purchase checkout."""
    user_id: str
    email: str
    credit_pack: Optional[str]


@dataclass
class CreateCreditPurchaseOutput:
    """Output from creating a credit purchase checkout."""
    checkout_url: str
    session_id: str


def execute(input: CreateCreditPurchaseInput) -> CreateCreditPurchaseOutput:
    """
    Create a credit purchase checkout session with validation.
    
    Business rules:
    - Credit pack must be provided
    - URLs are built from configuration
    
    Args:
        input: CreateCreditPurchaseInput with user data and pack ID
        
    Returns:
        CreateCreditPurchaseOutput with checkout URL and session ID
        
    Raises:
        ValueError: If business rules are violated
    """
    # Import here to avoid circular dependency
    from . import create_credit_purchase_checkout_use_case
    
    # Business rule: Credit pack is required
    if not input.credit_pack:
        raise ValueError("Credit pack is required for purchase")
    
    # Get configuration
    settings = get_settings()
    
    # Build URLs from configuration
    success_url = f"{settings.frontend_url}/subscription/success"
    cancel_url = f"{settings.frontend_url}/subscription/plans"
    
    # Delegate to actual checkout use case
    result = create_credit_purchase_checkout_use_case.execute(
        user_id=input.user_id,
        email=input.email,
        pack_id=input.credit_pack,
        success_url=success_url,
        cancel_url=cancel_url
    )
    
    return CreateCreditPurchaseOutput(
        checkout_url=result["checkout_url"],
        session_id=result["session_id"]
    )

