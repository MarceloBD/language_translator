"""
Tests for domain entity business logic.

This tests the core domain rules and validations that protect data integrity.
"""

import pytest
from datetime import datetime

from app.domain import (
    Subscription,
    CreditBalance,
    User,
)


class TestSubscriptionEntity:
    """Test Subscription entity business rules."""
    
    def test_update_tier_with_valid_tier_succeeds(self):
        """
        GIVEN a subscription
        WHEN update_tier is called with valid tier
        THEN tier is updated
        """
        # Arrange
        subscription = Subscription(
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
        
        # Act
        subscription.update_tier("basic")
        
        # Assert
        assert subscription.tier == "basic"
        assert subscription.updated_at > datetime(2024, 1, 1)
    
    def test_update_tier_with_invalid_tier_raises_error(self):
        """
        GIVEN a subscription
        WHEN update_tier is called with invalid tier
        THEN ValueError is raised
        """
        # Arrange
        subscription = Subscription(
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
        
        # Act & Assert
        with pytest.raises(ValueError, match="Invalid subscription tier"):
            subscription.update_tier("invalid_tier")
    
    def test_cancel_immediately_sets_status_canceled(self):
        """
        GIVEN an active subscription
        WHEN cancel is called with immediately=True
        THEN status is set to canceled
        """
        # Arrange
        subscription = Subscription(
            id="sub-123",
            user_id="user-123",
            tier="basic",
            status="active",
            stripe_customer_id="cus_123",
            stripe_subscription_id="sub_123",
            current_period_start=datetime(2024, 1, 1),
            current_period_end=datetime(2024, 2, 1),
            cancel_at_period_end=False,
            created_at=datetime(2024, 1, 1),
            updated_at=datetime(2024, 1, 1),
        )
        
        # Act
        subscription.cancel(immediately=True)
        
        # Assert
        assert subscription.status == "canceled"
        assert subscription.stripe_subscription_id is None
    
    def test_cancel_at_period_end_sets_flag(self):
        """
        GIVEN an active subscription
        WHEN cancel is called with immediately=False
        THEN cancel_at_period_end flag is set
        """
        # Arrange
        subscription = Subscription(
            id="sub-123",
            user_id="user-123",
            tier="basic",
            status="active",
            stripe_customer_id="cus_123",
            stripe_subscription_id="sub_123",
            current_period_start=datetime(2024, 1, 1),
            current_period_end=datetime(2024, 2, 1),
            cancel_at_period_end=False,
            created_at=datetime(2024, 1, 1),
            updated_at=datetime(2024, 1, 1),
        )
        
        # Act
        subscription.cancel(immediately=False)
        
        # Assert
        assert subscription.cancel_at_period_end is True
        assert subscription.status == "active"  # Still active until period end


class TestCreditBalanceEntity:
    """Test CreditBalance entity business rules."""
    
    def test_add_bonus_credits_increases_balance(self):
        """
        GIVEN a credit balance
        WHEN add_bonus_credits is called
        THEN bonus credits are increased
        """
        # Arrange
        balance = CreditBalance(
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
        
        # Act
        balance.add_bonus_credits(100)
        
        # Assert
        assert balance.bonus_credits == 150
    
    def test_add_negative_credits_raises_error(self):
        """
        GIVEN a credit balance
        WHEN add_bonus_credits is called with negative value
        THEN ValueError is raised
        """
        # Arrange
        balance = CreditBalance(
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
        
        # Act & Assert
        with pytest.raises(ValueError, match="Cannot add negative credits"):
            balance.add_bonus_credits(-50)
    
    def test_consume_credits_from_monthly_quota_first(self):
        """
        GIVEN a balance with monthly quota available
        WHEN consume_credits is called
        THEN monthly quota is consumed first
        """
        # Arrange
        balance = CreditBalance(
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
        
        # Act
        balance.consume_credits(30)
        
        # Assert
        assert balance.monthly_used == 50
        assert balance.bonus_credits == 50  # Bonus credits untouched
        assert balance.total_lifetime_pages == 230
    
    def test_consume_credits_uses_bonus_when_monthly_exhausted(self):
        """
        GIVEN a balance with monthly quota exhausted
        WHEN consume_credits is called
        THEN bonus credits are used
        """
        # Arrange
        balance = CreditBalance(
            id="bal-123",
            user_id="user-123",
            monthly_quota=100,
            monthly_used=95,
            bonus_credits=50,
            total_lifetime_pages=200,
            monthly_reset_at=datetime(2024, 2, 1),
            created_at=datetime(2024, 1, 1),
            updated_at=datetime(2024, 1, 1),
        )
        
        # Act - Try to consume 10 pages
        balance.consume_credits(10)
        
        # Assert
        assert balance.monthly_used == 100  # Monthly exhausted
        assert balance.bonus_credits == 45  # 5 pages taken from bonus
        assert balance.total_lifetime_pages == 210
    
    def test_consume_more_than_available_raises_error(self):
        """
        GIVEN a balance with limited credits
        WHEN consume_credits exceeds available
        THEN ValueError is raised
        """
        # Arrange
        balance = CreditBalance(
            id="bal-123",
            user_id="user-123",
            monthly_quota=100,
            monthly_used=100,
            bonus_credits=10,
            total_lifetime_pages=200,
            monthly_reset_at=datetime(2024, 2, 1),
            created_at=datetime(2024, 1, 1),
            updated_at=datetime(2024, 1, 1),
        )
        
        # Act & Assert
        with pytest.raises(ValueError, match="Not enough credits available"):
            balance.consume_credits(20)  # Only 10 available


class TestUserEntity:
    """Test User entity business rules."""
    
    def test_update_profile_with_full_name_succeeds(self):
        """
        GIVEN a user
        WHEN update_profile is called with full_name
        THEN full_name is updated
        """
        # Arrange
        user = User(
            id="user-123",
            email="test@example.com",
            full_name="Old Name",
            avatar_url="https://example.com/old.jpg",
            created_at=datetime(2024, 1, 1),
            updated_at=datetime(2024, 1, 1),
        )
        
        # Act
        user.update_profile(full_name="New Name")
        
        # Assert
        assert user.full_name == "New Name"
        assert user.updated_at > datetime(2024, 1, 1)
    
    def test_update_profile_with_avatar_url_succeeds(self):
        """
        GIVEN a user
        WHEN update_profile is called with avatar_url
        THEN avatar_url is updated
        """
        # Arrange
        user = User(
            id="user-123",
            email="test@example.com",
            full_name="Test User",
            avatar_url="https://example.com/old.jpg",
            created_at=datetime(2024, 1, 1),
            updated_at=datetime(2024, 1, 1),
        )
        
        # Act
        user.update_profile(avatar_url="https://example.com/new.jpg")
        
        # Assert
        assert user.avatar_url == "https://example.com/new.jpg"

