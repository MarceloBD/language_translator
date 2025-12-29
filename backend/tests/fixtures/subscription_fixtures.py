"""Subscription-related test fixtures."""

import pytest
from unittest.mock import Mock
from datetime import datetime

from app.domain import Subscription
from app.domain.interfaces.subscription_repository_interface import SubscriptionRepositoryInterface


@pytest.fixture
def mock_subscription_free():
    """
    Create a mock free tier subscription.
    
    Returns a subscription with:
    - Tier: free
    - Status: active
    - No Stripe IDs (not a paid subscription)
    """
    return Subscription(
        id="sub-123",
        user_id="user-123",
        tier="free",
        status="active",
        stripe_customer_id=None,
        stripe_subscription_id=None,
        current_period_start=None,
        current_period_end=None,
        cancel_at_period_end=False,
        created_at=datetime(2024, 1, 1),
        updated_at=datetime(2024, 1, 1),
    )


@pytest.fixture
def mock_subscription_basic():
    """
    Create a mock basic tier subscription.
    
    Returns a subscription with:
    - Tier: basic
    - Status: active
    - Stripe IDs set (paid subscription)
    - Active billing period
    """
    return Subscription(
        id="sub-123",
        user_id="user-123",
        tier="basic",
        status="active",
        stripe_customer_id="cus_123",
        stripe_subscription_id="sub_stripe_123",
        current_period_start=datetime(2024, 1, 1),
        current_period_end=datetime(2024, 2, 1),
        cancel_at_period_end=False,
        created_at=datetime(2024, 1, 1),
        updated_at=datetime(2024, 1, 1),
    )


@pytest.fixture
def mock_subscription_pro():
    """
    Create a mock pro tier subscription.
    
    Returns a subscription with:
    - Tier: pro
    - Status: active
    - Stripe IDs set (paid subscription)
    - Active billing period
    """
    return Subscription(
        id="sub-pro-456",
        user_id="user-premium-456",
        tier="pro",
        status="active",
        stripe_customer_id="cus_pro_456",
        stripe_subscription_id="sub_stripe_pro_456",
        current_period_start=datetime(2024, 1, 1),
        current_period_end=datetime(2024, 2, 1),
        cancel_at_period_end=False,
        created_at=datetime(2024, 1, 1),
        updated_at=datetime(2024, 1, 1),
    )


@pytest.fixture
def mock_subscription_canceled():
    """
    Create a mock canceled subscription.
    
    Returns a subscription that has been canceled.
    """
    return Subscription(
        id="sub-canceled-789",
        user_id="user-123",
        tier="basic",
        status="canceled",
        stripe_customer_id="cus_123",
        stripe_subscription_id=None,
        current_period_start=datetime(2024, 1, 1),
        current_period_end=datetime(2024, 2, 1),
        cancel_at_period_end=True,
        created_at=datetime(2024, 1, 1),
        updated_at=datetime(2024, 1, 15),
    )


@pytest.fixture
def mock_subscription_repository():
    """
    Create a mock subscription repository.
    
    Returns a Mock object that implements SubscriptionRepositoryInterface.
    Configure return values as needed in individual tests.
    """
    return Mock(spec=SubscriptionRepositoryInterface)

