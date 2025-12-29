"""Credit-related test fixtures."""

import pytest
from unittest.mock import Mock
from datetime import datetime

from app.domain import CreditBalance, CreditTransaction
from app.domain.interfaces.credit_balance_repository_interface import CreditBalanceRepositoryInterface
from app.domain.interfaces.credit_transaction_repository_interface import CreditTransactionRepositoryInterface


# ==========================================
# Credit Balance Fixtures
# ==========================================

@pytest.fixture
def mock_credit_balance_with_credits():
    """
    Create a mock credit balance with available credits.
    
    Returns a balance with:
    - Monthly quota: 100 pages
    - Monthly used: 20 pages
    - Bonus credits: 50 pages
    - Total available: 130 pages (80 + 50)
    """
    return CreditBalance(
        id="bal-123",
        user_id="user-123",
        monthly_quota=100,
        monthly_used=20,
        bonus_credits=50,
        total_lifetime_pages=200,
        monthly_reset_at=datetime(2024, 2, 1),
        created_at=datetime(2024, 1, 1),
        updated_at=datetime(2024, 1, 1),
    )


@pytest.fixture
def mock_credit_balance_low_credits():
    """
    Create a mock credit balance with low credits.
    
    Returns a balance with:
    - Monthly quota: 5 pages
    - Monthly used: 4 pages
    - Bonus credits: 0 pages
    - Total available: 1 page only
    """
    return CreditBalance(
        id="bal-123",
        user_id="user-123",
        monthly_quota=5,
        monthly_used=4,
        bonus_credits=0,
        total_lifetime_pages=50,
        monthly_reset_at=datetime(2024, 2, 1),
        created_at=datetime(2024, 1, 1),
        updated_at=datetime(2024, 1, 1),
    )


@pytest.fixture
def mock_credit_balance_no_credits():
    """
    Create a mock credit balance with zero credits.
    
    Returns a balance with:
    - Monthly quota: 5 pages
    - Monthly used: 5 pages (fully consumed)
    - Bonus credits: 0 pages
    - Total available: 0 pages
    """
    return CreditBalance(
        id="bal-456",
        user_id="user-456",
        monthly_quota=5,
        monthly_used=5,
        bonus_credits=0,
        total_lifetime_pages=100,
        monthly_reset_at=datetime(2024, 2, 1),
        created_at=datetime(2024, 1, 1),
        updated_at=datetime(2024, 1, 1),
    )


@pytest.fixture
def mock_credit_balance_pro_tier():
    """
    Create a mock credit balance for pro tier user.
    
    Returns a balance with:
    - Monthly quota: 500 pages
    - Monthly used: 50 pages
    - Bonus credits: 100 pages
    - Total available: 550 pages
    """
    return CreditBalance(
        id="bal-pro-789",
        user_id="user-premium-456",
        monthly_quota=500,
        monthly_used=50,
        bonus_credits=100,
        total_lifetime_pages=5000,
        monthly_reset_at=datetime(2024, 2, 1),
        created_at=datetime(2024, 1, 1),
        updated_at=datetime(2024, 1, 1),
    )


@pytest.fixture
def mock_credit_balance_repository():
    """
    Create a mock credit balance repository.
    
    Returns a Mock object that implements CreditBalanceRepositoryInterface.
    Configure return values as needed in individual tests.
    """
    return Mock(spec=CreditBalanceRepositoryInterface)


# ==========================================
# Credit Transaction Fixtures
# ==========================================

@pytest.fixture
def mock_credit_transaction():
    """
    Create a mock credit transaction.
    
    Returns a transaction for credit purchase.
    """
    return CreditTransaction(
        id="txn-123",
        user_id="user-123",
        transaction_type="credit_purchase",
        pages=100,
        description="Standard credit pack purchase",
        stripe_payment_id="pi_123",
        created_at=datetime(2024, 1, 1),
    )


@pytest.fixture
def mock_credit_transaction_repository():
    """
    Create a mock credit transaction repository.
    
    Returns a Mock object that implements CreditTransactionRepositoryInterface.
    Configure return values as needed in individual tests.
    """
    return Mock(spec=CreditTransactionRepositoryInterface)

