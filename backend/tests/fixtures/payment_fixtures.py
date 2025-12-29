"""Payment-related test fixtures."""

import pytest
from unittest.mock import Mock

from app.infrastructure.interfaces.payment_gateway import (
    PaymentGatewayInterface,
    CheckoutSessionResponse,
    CustomerResponse,
)


@pytest.fixture
def mock_payment_gateway():
    """
    Create a mock payment gateway.
    
    Returns a Mock object that implements PaymentGatewayInterface.
    This can be used to simulate Stripe operations without real API calls.
    
    Example usage in test:
        mock_payment_gateway.create_checkout_session.return_value = CheckoutSessionResponse(...)
    """
    return Mock(spec=PaymentGatewayInterface)


@pytest.fixture
def mock_stripe_customer_response():
    """
    Create a mock Stripe customer response.
    
    Returns a CustomerResponse with test customer ID.
    """
    return CustomerResponse(customer_id="cus_test_123")


@pytest.fixture
def mock_stripe_checkout_session_response():
    """
    Create a mock Stripe checkout session response.
    
    Returns a CheckoutSessionResponse with test session data.
    """
    return CheckoutSessionResponse(
        session_id="cs_test_123",
        checkout_url="https://checkout.stripe.com/pay/cs_test_123"
    )


@pytest.fixture
def configured_payment_gateway(
    mock_payment_gateway,
    mock_stripe_customer_response,
    mock_stripe_checkout_session_response,
):
    """
    Create a pre-configured payment gateway for common scenarios.
    
    Returns a payment gateway with typical responses already configured.
    Useful for tests that don't need custom payment gateway behavior.
    """
    mock_payment_gateway.get_or_create_customer.return_value = mock_stripe_customer_response
    mock_payment_gateway.create_checkout_session.return_value = mock_stripe_checkout_session_response
    mock_payment_gateway.cancel_subscription.return_value = True
    mock_payment_gateway.create_customer_portal.return_value = "https://billing.stripe.com/portal/test"
    
    return mock_payment_gateway

