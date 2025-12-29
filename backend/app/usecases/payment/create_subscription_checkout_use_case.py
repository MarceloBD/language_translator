"""Create subscription checkout use case - Clean Architecture compliant."""

from typing import Dict
from ...infrastructure.interfaces.payment_gateway import (
    PaymentGatewayInterface,
    CheckoutSessionRequest,
    CustomerRequest,
)
from ...domain import PaymentFailedError
from ..common import Result, Success, Failure
from .dtos import CreateSubscriptionCheckoutInput, CreateSubscriptionCheckoutOutput


# Tier to price ID mapping (configuration)
TIER_PRICE_MAP: Dict[str, str] = {}


def set_tier_price_map(price_map: Dict[str, str]):
    """Set tier to price ID mapping from configuration."""
    global TIER_PRICE_MAP
    TIER_PRICE_MAP = price_map


def execute(
    input: CreateSubscriptionCheckoutInput,
    payment_gateway: PaymentGatewayInterface,
) -> Result[CreateSubscriptionCheckoutOutput, PaymentFailedError]:
    """
    Create a checkout session for subscription purchase.
    
    Args:
        input: Input DTO with user info and tier
        payment_gateway: Payment gateway interface (injected)
        
    Returns:
        Result with checkout URL and session ID, or PaymentFailedError
    """
    try:
        # Get price ID for tier
        price_id = TIER_PRICE_MAP.get(input.tier)
        if not price_id:
            return Failure(PaymentFailedError(f"No price ID configured for tier: {input.tier}"))
        
        # Get or create customer
        customer_response = payment_gateway.get_or_create_customer(
            CustomerRequest(user_id=input.user_id, email=input.email)
        )
        
        # Create checkout session
        session_response = payment_gateway.create_checkout_session(
            CheckoutSessionRequest(
                customer_id=customer_response.customer_id,
                price_id=price_id,
                mode="subscription",
                success_url=f"{input.success_url}?session_id={{CHECKOUT_SESSION_ID}}",
                cancel_url=input.cancel_url,
                metadata={
                    "user_id": input.user_id,
                    "tier": input.tier,
                },
                quantity=1,
            )
        )
        
        return Success(CreateSubscriptionCheckoutOutput(
            checkout_url=session_response.checkout_url,
            session_id=session_response.session_id,
        ))
        
    except Exception as e:
        return Failure(PaymentFailedError(f"Failed to create checkout: {str(e)}"))
