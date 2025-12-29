"""
Tests for payment gateway operations - Critical payment flow.

This tests the payment-related operations that are essential for revenue:
1. Creating subscription checkouts
2. Creating credit purchase checkouts
3. Customer portal access
"""

import pytest
from unittest.mock import Mock

from app.usecases.payment.dtos import (
    CreateSubscriptionCheckoutInput,
    CreateCreditPurchaseInput,
    CreateCustomerPortalInput,
)
from app.usecases.payment import (
    create_subscription_checkout_use_case,
    create_credit_purchase_checkout_use_case,
    create_customer_portal_session_use_case,
)
from app.infrastructure.interfaces.payment_gateway import (
    CheckoutSessionRequest,
    CheckoutSessionResponse,
    CustomerResponse,
)
from app.domain import PaymentFailedError


class TestSubscriptionCheckoutFlow:
    """Test subscription checkout creation."""
    
    def test_create_basic_subscription_checkout_success(self, mock_payment_gateway):
        """
        GIVEN a user wanting to subscribe to basic tier
        WHEN checkout session is created
        THEN gateway creates checkout with correct parameters
        """
        # Arrange
        mock_payment_gateway.get_or_create_customer.return_value = CustomerResponse(
            customer_id="cus_123"
        )
        mock_payment_gateway.create_checkout_session.return_value = CheckoutSessionResponse(
            session_id="cs_123",
            checkout_url="https://checkout.stripe.com/cs_123"
        )
        
        # Set up tier price mapping
        create_subscription_checkout_use_case.set_tier_price_map({
            "basic": "price_basic_123",
            "pro": "price_pro_123"
        })
        
        input_dto = CreateSubscriptionCheckoutInput(
            user_id="user-123",
            email="test@example.com",
            tier="basic",
        )
        
        # Act
        result = create_subscription_checkout_use_case.execute(
            input=input_dto,
            payment_gateway=mock_payment_gateway,
        )
        
        # Assert
        assert result.is_success
        assert result.value.checkout_url == "https://checkout.stripe.com/cs_123"
        assert result.value.session_id == "cs_123"
        
        # Verify customer was created/fetched
        mock_payment_gateway.get_or_create_customer.assert_called_once()
        
        # Verify checkout session was created with correct parameters
        call_args = mock_payment_gateway.create_checkout_session.call_args
        request = call_args[0][0]
        assert request.customer_id == "cus_123"
        assert request.mode == "subscription"
        assert request.metadata["tier"] == "basic"
    
    def test_create_checkout_with_invalid_tier_fails(self, mock_payment_gateway):
        """
        GIVEN a user trying to subscribe to invalid tier
        WHEN checkout session is attempted
        THEN operation fails with validation error
        """
        # Arrange
        create_subscription_checkout_use_case.set_tier_price_map({
            "basic": "price_basic_123",
            "pro": "price_pro_123"
        })
        
        input_dto = CreateSubscriptionCheckoutInput(
            user_id="user-123",
            email="test@example.com",
            tier="invalid_tier",
        )
        
        # Act
        result = create_subscription_checkout_use_case.execute(
            input=input_dto,
            payment_gateway=mock_payment_gateway,
        )
        
        # Assert
        assert result.is_failure
        assert isinstance(result.error, PaymentFailedError)
        
        # Verify no checkout was created
        mock_payment_gateway.create_checkout_session.assert_not_called()


class TestCreditPurchaseFlow:
    """Test credit pack purchase checkout."""
    
    def test_create_credit_purchase_checkout_success(self, mock_payment_gateway):
        """
        GIVEN a user wanting to purchase credit pack
        WHEN checkout session is created
        THEN gateway creates one-time payment checkout
        """
        # Arrange
        mock_payment_gateway.get_or_create_customer.return_value = CustomerResponse(
            customer_id="cus_123"
        )
        mock_payment_gateway.create_checkout_session.return_value = CheckoutSessionResponse(
            session_id="cs_456",
            checkout_url="https://checkout.stripe.com/cs_456"
        )
        
        # Set up credit pack configuration
        create_credit_purchase_checkout_use_case.set_credit_pack_config(
            packs={
                "standard": {"pages": 100, "price": 14.99},
                "pro": {"pages": 500, "price": 49.99}
            },
            price_map={
                "standard": "price_credits_100",
                "pro": "price_credits_500"
            }
        )
        
        input_dto = CreateCreditPurchaseInput(
            user_id="user-123",
            email="test@example.com",
            credit_pack="standard",
        )
        
        # Act
        result = create_credit_purchase_checkout_use_case.execute(
            input=input_dto,
            payment_gateway=mock_payment_gateway,
        )
        
        # Assert
        assert result.is_success
        assert result.value.checkout_url == "https://checkout.stripe.com/cs_456"
        
        # Verify checkout was created for one-time payment
        call_args = mock_payment_gateway.create_checkout_session.call_args
        request = call_args[0][0]
        assert request.mode == "payment"  # One-time payment
        assert request.metadata["pack_id"] == "standard"
        assert request.metadata["pages"] == "100"


class TestCustomerPortalFlow:
    """Test customer portal access."""
    
    def test_create_portal_session_success(
        self,
        mock_subscription_basic,
        mock_subscription_repository,
        mock_payment_gateway,
    ):
        """
        GIVEN a user with active Stripe subscription
        WHEN they access customer portal
        THEN portal URL is generated
        """
        # Arrange
        mock_subscription_repository.get_subscription_by_user_id.return_value = mock_subscription_basic
        mock_payment_gateway.create_customer_portal.return_value = "https://billing.stripe.com/portal/123"
        
        input_dto = CreateCustomerPortalInput(user_id="user-123")
        
        # Act
        result = create_customer_portal_session_use_case.execute(
            input=input_dto,
            payment_gateway=mock_payment_gateway,
            subscription_repository=mock_subscription_repository,
            return_url="https://app.example.com/account"
        )
        
        # Assert
        assert result.is_success
        assert "billing.stripe.com" in result.value.portal_url
        
        # Verify portal was created with customer ID
        mock_payment_gateway.create_customer_portal.assert_called_once_with(
            "cus_123",
            "https://app.example.com/account"
        )
    
    def test_create_portal_without_stripe_customer_fails(
        self,
        mock_subscription_free,
        mock_subscription_repository,
        mock_payment_gateway,
    ):
        """
        GIVEN a user without Stripe customer ID
        WHEN they try to access portal
        THEN operation fails
        """
        # Arrange
        mock_subscription_repository.get_subscription_by_user_id.return_value = mock_subscription_free
        
        input_dto = CreateCustomerPortalInput(user_id="user-123")
        
        # Act
        result = create_customer_portal_session_use_case.execute(
            input=input_dto,
            payment_gateway=mock_payment_gateway,
            subscription_repository=mock_subscription_repository,
            return_url="https://app.example.com/account"
        )
        
        # Assert
        assert result.is_failure
        
        # Verify portal creation was not attempted
        mock_payment_gateway.create_customer_portal.assert_not_called()

