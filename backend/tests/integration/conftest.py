"""
Integration test configuration.

Integration tests are for testing with real external services
(database, Stripe, etc.) in a controlled test environment.
"""

import pytest


@pytest.fixture(scope="session")
def test_database():
    """
    Test database connection.
    
    Sets up a test database for integration tests.
    Should be isolated from production data.
    
    Example usage:
        def test_repository(test_database):
            # Test with real database
            pass
    """
    # TODO: Implement when test database is configured
    # 1. Connect to test database
    # 2. Run migrations
    # 3. Yield connection
    # 4. Cleanup
    raise NotImplementedError("Test database not yet configured")


@pytest.fixture
def stripe_test_client():
    """
    Stripe client configured with test API keys.
    
    Example usage:
        def test_stripe_operation(stripe_test_client):
            # Test with real Stripe test mode
            pass
    """
    # TODO: Implement when Stripe test keys are available
    # import stripe
    # stripe.api_key = os.getenv("STRIPE_TEST_SECRET_KEY")
    # return stripe
    raise NotImplementedError("Stripe test client not yet configured")
