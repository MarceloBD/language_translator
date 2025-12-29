"""
Pytest configuration and shared fixtures.

This file imports all fixtures from the fixtures/ directory,
making them available to all tests automatically.

Fixtures are organized by domain:
- fixtures/user_fixtures.py - User-related fixtures
- fixtures/subscription_fixtures.py - Subscription-related fixtures
- fixtures/credit_fixtures.py - Credit balance and transaction fixtures
- fixtures/payment_fixtures.py - Payment gateway fixtures
- fixtures/usage_fixtures.py - Usage record fixtures
"""

import pytest

# Import all fixtures to make them available to tests
pytest_plugins = [
    "tests.fixtures.user_fixtures",
    "tests.fixtures.subscription_fixtures",
    "tests.fixtures.credit_fixtures",
    "tests.fixtures.payment_fixtures",
    "tests.fixtures.usage_fixtures",
]


# Global test configuration
@pytest.fixture(autouse=True)
def reset_singletons():
    """
    Reset any singleton state between tests.
    
    This fixture runs automatically before each test to ensure
    test isolation and prevent state leakage.
    """
    # Add any singleton reset logic here if needed
    yield
    # Cleanup after test


@pytest.fixture(scope="session")
def test_config():
    """
    Provide test configuration settings.
    
    Returns a dictionary with test-specific configuration.
    Scope is 'session' so it's created once per test session.
    """
    return {
        "test_mode": True,
        "mock_external_services": True,
        "test_database": "test_db",
    }
