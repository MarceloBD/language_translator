"""Stripe payment gateway implementation."""

import stripe
from typing import Optional

from ..interfaces.payment_gateway import (
    PaymentGatewayInterface,
    CheckoutSessionRequest,
    CheckoutSessionResponse,
    CustomerRequest,
    CustomerResponse,
)


class PaymentGatewayError(Exception):
    """Exception raised when payment gateway operation fails."""
    pass


class StripeGateway:
    """
    Stripe implementation of PaymentGatewayInterface.
    
    This is the ONLY place in the application that imports and uses the Stripe SDK.
    All Stripe-specific logic is contained here.
    """
    
    def __init__(self, api_key: str):
        """
        Initialize Stripe gateway.
        
        Args:
            api_key: Stripe secret API key
        """
        stripe.api_key = api_key
    
    def get_or_create_customer(self, request: CustomerRequest) -> CustomerResponse:
        """
        Get existing Stripe customer or create new one.
        
        Args:
            request: Customer request with user_id and email
            
        Returns:
            CustomerResponse with Stripe customer ID
            
        Raises:
            PaymentGatewayError: If operation fails
        """
        try:
            # Try to find existing customer by user_id in metadata
            customers = stripe.Customer.list(limit=1, email=request.email)
            
            if customers.data:
                # Found existing customer
                customer = customers.data[0]
            else:
                # Create new customer
                customer = stripe.Customer.create(
                    email=request.email,
                    metadata={"user_id": request.user_id}
                )
            
            return CustomerResponse(customer_id=customer.id)
        
        except stripe.error.StripeError as e:
            raise PaymentGatewayError(f"Failed to get/create customer: {str(e)}")
    
    def create_checkout_session(self, request: CheckoutSessionRequest) -> CheckoutSessionResponse:
        """
        Create Stripe checkout session.
        
        Args:
            request: Checkout configuration
            
        Returns:
            CheckoutSessionResponse with session ID and URL
            
        Raises:
            PaymentGatewayError: If session creation fails
        """
        try:
            session = stripe.checkout.Session.create(
                customer=request.customer_id,
                mode=request.mode,
                line_items=[{
                    "price": request.price_id,
                    "quantity": request.quantity
                }],
                success_url=request.success_url,
                cancel_url=request.cancel_url,
                metadata=request.metadata,
            )
            
            return CheckoutSessionResponse(
                session_id=session.id,
                checkout_url=session.url
            )
        
        except stripe.error.StripeError as e:
            raise PaymentGatewayError(f"Failed to create checkout session: {str(e)}")
    
    def get_checkout_session(self, session_id: str) -> dict:
        """
        Get Stripe checkout session details.
        
        Args:
            session_id: Stripe session ID
            
        Returns:
            Session details dictionary
            
        Raises:
            PaymentGatewayError: If session not found
        """
        try:
            session = stripe.checkout.Session.retrieve(session_id)
            return {
                "id": session.id,
                "customer": session.customer,
                "payment_status": session.payment_status,
                "status": session.status,
                "metadata": session.metadata,
            }
        
        except stripe.error.StripeError as e:
            raise PaymentGatewayError(f"Failed to get checkout session: {str(e)}")
    
    def create_customer_portal(self, customer_id: str, return_url: str) -> str:
        """
        Create Stripe customer portal session.
        
        Args:
            customer_id: Stripe customer ID
            return_url: URL to return to
            
        Returns:
            Portal session URL
            
        Raises:
            PaymentGatewayError: If portal creation fails
        """
        try:
            session = stripe.billing_portal.Session.create(
                customer=customer_id,
                return_url=return_url,
            )
            return session.url
        
        except stripe.error.StripeError as e:
            raise PaymentGatewayError(f"Failed to create customer portal: {str(e)}")
    
    def cancel_subscription(self, subscription_id: str, immediately: bool = False) -> bool:
        """
        Cancel Stripe subscription.
        
        Args:
            subscription_id: Stripe subscription ID
            immediately: Cancel now vs at period end
            
        Returns:
            True if successful
            
        Raises:
            PaymentGatewayError: If cancellation fails
        """
        try:
            if immediately:
                stripe.Subscription.delete(subscription_id)
            else:
                stripe.Subscription.modify(
                    subscription_id,
                    cancel_at_period_end=True
                )
            return True
        
        except stripe.error.StripeError as e:
            raise PaymentGatewayError(f"Failed to cancel subscription: {str(e)}")
    
    def verify_webhook_signature(self, payload: bytes, signature: str, secret: str) -> dict:
        """
        Verify Stripe webhook signature.
        
        Args:
            payload: Raw webhook body
            signature: Stripe-Signature header
            secret: Webhook secret
            
        Returns:
            Verified event dictionary
            
        Raises:
            PaymentGatewayError: If verification fails
        """
        try:
            event = stripe.Webhook.construct_event(
                payload,
                signature,
                secret
            )
            return event
        
        except ValueError:
            raise PaymentGatewayError("Invalid webhook payload")
        except stripe.error.SignatureVerificationError:
            raise PaymentGatewayError("Invalid webhook signature")

