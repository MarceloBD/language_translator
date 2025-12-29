"""Update subscription tier use case - Clean Architecture with full DI."""

from ...domain import SubscriptionNotFoundError
from ...domain.interfaces.subscription_repository_interface import SubscriptionRepositoryInterface
from ...domain.interfaces.credit_balance_repository_interface import CreditBalanceRepositoryInterface
from ..common import Result, Success, Failure
from .dtos import UpdateSubscriptionTierInput, UpdateSubscriptionTierOutput


# Tier quota mapping
TIER_QUOTAS = {
    "free": 5,
    "basic": 100,
    "pro": 500,
}


def execute(
    input: UpdateSubscriptionTierInput,
    subscription_repository: SubscriptionRepositoryInterface,
    credit_balance_repository: CreditBalanceRepositoryInterface,
) -> Result[UpdateSubscriptionTierOutput, SubscriptionNotFoundError]:
    """
    Update user's subscription tier and adjust credit quota.
    
    Args:
        input: Input DTO with user ID and new tier
        subscription_repository: Subscription repository (injected)
        credit_balance_repository: Credit balance repository (injected)
        
    Returns:
        Result with update status and new quota, or error
    """
    try:
        # Get subscription entity
        subscription = subscription_repository.get_subscription_by_user_id(input.user_id)
        if not subscription:
            return Failure(SubscriptionNotFoundError(input.user_id))
        
        # Update tier in domain entity (with validation)
        subscription.update_tier(input.new_tier)
        
        # Persist updated entity
        updated_subscription = subscription_repository.update_subscription(subscription)
        if not updated_subscription:
            return Failure(SubscriptionNotFoundError(input.user_id))
        
        # Update credit balance quota
        new_quota = TIER_QUOTAS.get(input.new_tier, 5)
        balance = credit_balance_repository.get_balance_by_user_id(input.user_id)
        
        if balance:
            # Update quota in domain entity
            balance.update_quota(new_quota)
            # Persist updated entity
            credit_balance_repository.update_balance(balance)
        
        return Success(UpdateSubscriptionTierOutput(
            success=True,
            new_tier=input.new_tier,
            new_monthly_quota=new_quota,
        ))
        
    except ValueError as e:
        return Failure(SubscriptionNotFoundError(f"{input.user_id}: {str(e)}"))
    except Exception as e:
        return Failure(SubscriptionNotFoundError(f"{input.user_id}: Failed to update - {str(e)}"))
