"""Payment gateway interface - Abstract payment provider operations."""

from typing import Protocol, Optional
from dataclasses import dataclass


@dataclass
class CheckoutSessionRequest:
    """Request to create a checkout session."""
    customer_id: str
    price_id: str
    mode: str  # "subscription" or "payment"
    success_url: str
    cancel_url: str
    metadata: dict
    quantity: int = 1


@dataclass
class CheckoutSessionResponse:
    """Response from creating a checkout session."""
    session_id: str
    checkout_url: str


@dataclass
class CustomerRequest:
    """Request to get or create a customer."""
    user_id: str
    email: str


@dataclass
class CustomerResponse:
    """Response with customer information."""
    customer_id: str


class PaymentGatewayInterface(Protocol):
    """
    Interface for payment gateway operations.
    
    This abstraction allows us to:
    - Swap payment providers (Stripe → PayPal, Square, etc.)
    - Mock payments for testing
    - Keep use cases independent of payment infrastructure
    """
    
    def get_or_create_customer(self, request: CustomerRequest) -> CustomerResponse:
        """
        Get existing customer or create new one.
        
        Args:
            request: Customer creation/lookup request
            
        Returns:
            CustomerResponse with customer ID
            
        Raises:
            PaymentGatewayError: If operation fails
        """
        ...
    
    def create_checkout_session(self, request: CheckoutSessionRequest) -> CheckoutSessionResponse:
        """
        Create a checkout session for payment/subscription.
        
        Args:
            request: Checkout session configuration
            
        Returns:
            CheckoutSessionResponse with session ID and URL
            
        Raises:
            PaymentGatewayError: If session creation fails
        """
        ...
    
    def get_checkout_session(self, session_id: str) -> dict:
        """
        Get checkout session details.
        
        Args:
            session_id: Checkout session ID
            
        Returns:
            Session details dictionary
            
        Raises:
            PaymentGatewayError: If session not found
        """
        ...
    
    def create_customer_portal(self, customer_id: str, return_url: str) -> str:
        """
        Create customer portal session.
        
        Args:
            customer_id: Customer ID
            return_url: URL to return to after portal session
            
        Returns:
            Portal session URL
            
        Raises:
            PaymentGatewayError: If portal creation fails
        """
        ...
    
    def cancel_subscription(self, subscription_id: str, immediately: bool = False) -> bool:
        """
        Cancel a subscription.
        
        Args:
            subscription_id: Subscription ID
            immediately: If True, cancel now; if False, cancel at period end
            
        Returns:
            True if cancellation successful
            
        Raises:
            PaymentGatewayError: If cancellation fails
        """
        ...
    
    def verify_webhook_signature(self, payload: bytes, signature: str, secret: str) -> dict:
        """
        Verify webhook signature and parse event.
        
        Args:
            payload: Raw webhook payload
            signature: Signature header
            secret: Webhook secret
            
        Returns:
            Verified event dictionary
            
        Raises:
            PaymentGatewayError: If signature verification fails
        """
        ...

