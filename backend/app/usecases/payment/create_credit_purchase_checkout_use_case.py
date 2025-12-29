"""Create credit purchase checkout use case - Clean Architecture compliant."""

from typing import Dict
from ...infrastructure.interfaces.payment_gateway import (
    PaymentGatewayInterface,
    CheckoutSessionRequest,
    CustomerRequest,
)
from ...domain import PaymentFailedError, InvalidCreditPackError
from ..common import Result, Success, Failure
from .dtos import CreateCreditPurchaseInput, CreateCreditPurchaseOutput


# Credit pack configurations
CREDIT_PACKS: Dict[str, Dict] = {}
PACK_PRICE_MAP: Dict[str, str] = {}


def set_credit_pack_config(packs: Dict[str, Dict], price_map: Dict[str, str]):
    """Set credit pack configurations and price IDs."""
    global CREDIT_PACKS, PACK_PRICE_MAP
    CREDIT_PACKS = packs
    PACK_PRICE_MAP = price_map


def execute(
    input: CreateCreditPurchaseInput,
    payment_gateway: PaymentGatewayInterface,
) -> Result[CreateCreditPurchaseOutput, PaymentFailedError]:
    """
    Create a checkout session for credit pack purchase.
    
    Args:
        input: Input DTO with user info and pack ID
        payment_gateway: Payment gateway interface (injected)
        
    Returns:
        Result with checkout URL and session ID, or error
    """
    try:
        # Get price ID and pack config
        price_id = PACK_PRICE_MAP.get(input.credit_pack)
        pack_config = CREDIT_PACKS.get(input.credit_pack)
        
        if not price_id or not pack_config:
            return Failure(InvalidCreditPackError(input.credit_pack))
        
        # Get or create customer
        customer_response = payment_gateway.get_or_create_customer(
            CustomerRequest(user_id=input.user_id, email=input.email)
        )
        
        # Create checkout session
        session_response = payment_gateway.create_checkout_session(
            CheckoutSessionRequest(
                customer_id=customer_response.customer_id,
                price_id=price_id,
                mode="payment",
                success_url=f"{input.success_url}?session_id={{CHECKOUT_SESSION_ID}}",
                cancel_url=input.cancel_url,
                metadata={
                    "user_id": input.user_id,
                    "pack_id": input.credit_pack,
                    "pages": str(pack_config["pages"]),
                },
                quantity=1,
            )
        )
        
        return Success(CreateCreditPurchaseOutput(
            checkout_url=session_response.checkout_url,
            session_id=session_response.session_id,
        ))
        
    except Exception as e:
        return Failure(PaymentFailedError(f"Failed to create checkout: {str(e)}"))
