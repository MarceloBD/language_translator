"""
Tests for the main subscription flow - Critical path testing.

This tests the primary user journey:
1. User upgrades subscription
2. System updates tier and adjusts quota
3. User consumes credits
4. User cancels subscription
"""

import pytest
from unittest.mock import Mock, call
from datetime import datetime

from app.usecases.subscription.dtos import (
    UpdateSubscriptionTierInput,
    AddBonusCreditsInput,
)
from app.usecases.payment.dtos import CancelSubscriptionInput
from app.usecases.subscription import update_subscription_tier_use_case, add_bonus_credits_use_case
from app.usecases.payment import cancel_subscription_use_case
from app.domain import SubscriptionNotFoundError, InsufficientCreditsError


class TestSubscriptionUpgradeFlow:
    """Test the critical subscription upgrade flow."""
    
    def test_upgrade_from_free_to_basic_success(
        self,
        mock_subscription_free,
        mock_subscription_repository,
        mock_credit_balance_repository,
        mock_credit_balance_with_credits,
    ):
        """
        GIVEN a user with free subscription
        WHEN they upgrade to basic tier
        THEN subscription tier is updated AND credit quota is increased
        """
        # Arrange
        mock_subscription_repository.get_subscription_by_user_id.return_value = mock_subscription_free
        mock_subscription_repository.update_subscription.return_value = mock_subscription_free
        mock_credit_balance_repository.get_balance_by_user_id.return_value = mock_credit_balance_with_credits
        
        input_dto = UpdateSubscriptionTierInput(
            user_id="user-123",
            new_tier="basic"
        )
        
        # Act
        result = update_subscription_tier_use_case.execute(
            input=input_dto,
            subscription_repository=mock_subscription_repository,
            credit_balance_repository=mock_credit_balance_repository,
        )
        
        # Assert
        assert result.is_success
        assert result.value.new_tier == "basic"
        assert result.value.new_monthly_quota == 100
        
        # Verify subscription entity was updated
        mock_subscription_repository.get_subscription_by_user_id.assert_called_once_with("user-123")
        mock_subscription_repository.update_subscription.assert_called_once()
        
        # Verify credit balance was updated
        mock_credit_balance_repository.get_balance_by_user_id.assert_called_once_with("user-123")
        mock_credit_balance_repository.update_balance.assert_called_once()
    
    def test_upgrade_with_invalid_tier_fails(
        self,
        mock_subscription_free,
        mock_subscription_repository,
        mock_credit_balance_repository,
    ):
        """
        GIVEN a user with a subscription
        WHEN they try to upgrade to invalid tier
        THEN operation fails with validation error
        """
        # Arrange
        mock_subscription_repository.get_subscription_by_user_id.return_value = mock_subscription_free
        
        input_dto = UpdateSubscriptionTierInput(
            user_id="user-123",
            new_tier="invalid_tier"  # Invalid tier
        )
        
        # Act
        result = update_subscription_tier_use_case.execute(
            input=input_dto,
            subscription_repository=mock_subscription_repository,
            credit_balance_repository=mock_credit_balance_repository,
        )
        
        # Assert
        assert result.is_failure
        assert isinstance(result.error, SubscriptionNotFoundError)
        
        # Verify no updates were made
        mock_subscription_repository.update_subscription.assert_not_called()
        mock_credit_balance_repository.update_balance.assert_not_called()
    
    def test_upgrade_nonexistent_user_fails(
        self,
        mock_subscription_repository,
        mock_credit_balance_repository,
    ):
        """
        GIVEN a user ID that doesn't exist
        WHEN they try to upgrade
        THEN operation fails with not found error
        """
        # Arrange
        mock_subscription_repository.get_subscription_by_user_id.return_value = None
        
        input_dto = UpdateSubscriptionTierInput(
            user_id="nonexistent-user",
            new_tier="basic"
        )
        
        # Act
        result = update_subscription_tier_use_case.execute(
            input=input_dto,
            subscription_repository=mock_subscription_repository,
            credit_balance_repository=mock_credit_balance_repository,
        )
        
        # Assert
        assert result.is_failure
        assert isinstance(result.error, SubscriptionNotFoundError)


class TestBonusCreditsFlow:
    """Test bonus credits purchase flow."""
    
    def test_add_bonus_credits_success(
        self,
        mock_credit_balance_with_credits,
        mock_credit_balance_repository,
        mock_credit_transaction_repository,
    ):
        """
        GIVEN a user with existing credit balance
        WHEN they purchase bonus credits
        THEN credits are added AND transaction is recorded
        """
        # Arrange
        mock_credit_balance_repository.get_balance_by_user_id.return_value = mock_credit_balance_with_credits
        mock_credit_balance_repository.update_balance.return_value = mock_credit_balance_with_credits
        
        input_dto = AddBonusCreditsInput(
            user_id="user-123",
            pages=100,
            description="Credit pack purchase",
            stripe_payment_id="pi_123"
        )
        
        # Act
        result = add_bonus_credits_use_case.execute(
            input=input_dto,
            credit_balance_repository=mock_credit_balance_repository,
            credit_transaction_repository=mock_credit_transaction_repository,
        )
        
        # Assert
        assert result.is_success
        assert result.value.success is True
        
        # Verify balance was updated
        mock_credit_balance_repository.update_balance.assert_called_once()
        
        # Verify transaction was recorded
        mock_credit_transaction_repository.create_transaction.assert_called_once_with(
            user_id="user-123",
            transaction_type="credit_purchase",
            pages=100,
            description="Credit pack purchase",
            stripe_payment_id="pi_123"
        )
    
    def test_add_negative_credits_fails(
        self,
        mock_credit_balance_with_credits,
        mock_credit_balance_repository,
        mock_credit_transaction_repository,
    ):
        """
        GIVEN a user
        WHEN they try to add negative credits
        THEN operation fails with validation error
        """
        # Arrange
        mock_credit_balance_repository.get_balance_by_user_id.return_value = mock_credit_balance_with_credits
        
        input_dto = AddBonusCreditsInput(
            user_id="user-123",
            pages=-50,  # Negative pages
            description="Invalid purchase"
        )
        
        # Act
        result = add_bonus_credits_use_case.execute(
            input=input_dto,
            credit_balance_repository=mock_credit_balance_repository,
            credit_transaction_repository=mock_credit_transaction_repository,
        )
        
        # Assert
        assert result.is_failure
        assert isinstance(result.error, InsufficientCreditsError)


class TestSubscriptionCancellationFlow:
    """Test subscription cancellation flow."""
    
    def test_cancel_subscription_at_period_end_success(
        self,
        mock_subscription_basic,
        mock_subscription_repository,
        mock_payment_gateway,
    ):
        """
        GIVEN a user with active paid subscription
        WHEN they cancel at period end
        THEN subscription is marked for cancellation via gateway
        """
        # Arrange
        mock_subscription_repository.get_subscription_by_user_id.return_value = mock_subscription_basic
        mock_payment_gateway.cancel_subscription.return_value = True
        
        input_dto = CancelSubscriptionInput(
            user_id="user-123",
            immediately=False
        )
        
        # Act
        result = cancel_subscription_use_case.execute(
            input=input_dto,
            payment_gateway=mock_payment_gateway,
            subscription_repository=mock_subscription_repository,
        )
        
        # Assert
        assert result.is_success
        assert "period end" in result.value.message.lower()
        
        # Verify gateway was called
        mock_payment_gateway.cancel_subscription.assert_called_once_with(
            "sub_stripe_123",
            immediately=False
        )
        
        # Verify subscription entity was updated
        mock_subscription_repository.update_subscription.assert_called_once()
    
    def test_cancel_subscription_immediately_success(
        self,
        mock_subscription_basic,
        mock_subscription_repository,
        mock_payment_gateway,
    ):
        """
        GIVEN a user with active paid subscription
        WHEN they cancel immediately
        THEN subscription is canceled right away via gateway
        """
        # Arrange
        mock_subscription_repository.get_subscription_by_user_id.return_value = mock_subscription_basic
        mock_payment_gateway.cancel_subscription.return_value = True
        
        input_dto = CancelSubscriptionInput(
            user_id="user-123",
            immediately=True
        )
        
        # Act
        result = cancel_subscription_use_case.execute(
            input=input_dto,
            payment_gateway=mock_payment_gateway,
            subscription_repository=mock_subscription_repository,
        )
        
        # Assert
        assert result.is_success
        assert "immediately" in result.value.message.lower()
        
        # Verify gateway was called with immediately=True
        mock_payment_gateway.cancel_subscription.assert_called_once_with(
            "sub_stripe_123",
            immediately=True
        )
    
    def test_cancel_subscription_without_stripe_id_fails(
        self,
        mock_subscription_free,
        mock_subscription_repository,
        mock_payment_gateway,
    ):
        """
        GIVEN a user with free subscription (no Stripe ID)
        WHEN they try to cancel
        THEN operation fails because there's no paid subscription
        """
        # Arrange
        mock_subscription_repository.get_subscription_by_user_id.return_value = mock_subscription_free
        
        input_dto = CancelSubscriptionInput(
            user_id="user-123",
            immediately=False
        )
        
        # Act
        result = cancel_subscription_use_case.execute(
            input=input_dto,
            payment_gateway=mock_payment_gateway,
            subscription_repository=mock_subscription_repository,
        )
        
        # Assert
        assert result.is_failure
        
        # Verify gateway was NOT called
        mock_payment_gateway.cancel_subscription.assert_not_called()


class TestCompleteSubscriptionJourney:
    """Test the complete subscription lifecycle."""
    
    def test_full_user_journey(
        self,
        mock_subscription_free,
        mock_subscription_basic,
        mock_credit_balance_with_credits,
        mock_subscription_repository,
        mock_credit_balance_repository,
        mock_credit_transaction_repository,
        mock_payment_gateway,
    ):
        """
        GIVEN a new user with free subscription
        WHEN they:
          1. Upgrade to basic
          2. Purchase bonus credits
          3. Cancel subscription
        THEN all operations succeed in sequence
        """
        # Step 1: Upgrade to basic
        mock_subscription_repository.get_subscription_by_user_id.return_value = mock_subscription_free
        mock_subscription_repository.update_subscription.return_value = mock_subscription_basic
        mock_credit_balance_repository.get_balance_by_user_id.return_value = mock_credit_balance_with_credits
        
        upgrade_result = update_subscription_tier_use_case.execute(
            input=UpdateSubscriptionTierInput(user_id="user-123", new_tier="basic"),
            subscription_repository=mock_subscription_repository,
            credit_balance_repository=mock_credit_balance_repository,
        )
        
        assert upgrade_result.is_success
        assert upgrade_result.value.new_tier == "basic"
        
        # Step 2: Purchase bonus credits
        mock_credit_balance_repository.update_balance.return_value = mock_credit_balance_with_credits
        
        credits_result = add_bonus_credits_use_case.execute(
            input=AddBonusCreditsInput(
                user_id="user-123",
                pages=100,
                description="Credit pack",
                stripe_payment_id="pi_123"
            ),
            credit_balance_repository=mock_credit_balance_repository,
            credit_transaction_repository=mock_credit_transaction_repository,
        )
        
        assert credits_result.is_success
        
        # Step 3: Cancel subscription
        mock_subscription_repository.get_subscription_by_user_id.return_value = mock_subscription_basic
        mock_payment_gateway.cancel_subscription.return_value = True
        
        cancel_result = cancel_subscription_use_case.execute(
            input=CancelSubscriptionInput(user_id="user-123", immediately=False),
            payment_gateway=mock_payment_gateway,
            subscription_repository=mock_subscription_repository,
        )
        
        assert cancel_result.is_success
        
        # Verify the complete flow executed
        assert mock_subscription_repository.get_subscription_by_user_id.call_count >= 2
        assert mock_subscription_repository.update_subscription.call_count >= 2
        assert mock_credit_balance_repository.update_balance.call_count >= 2
        assert mock_credit_transaction_repository.create_transaction.call_count == 1
        assert mock_payment_gateway.cancel_subscription.call_count == 1

