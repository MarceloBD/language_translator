"""
FastAPI Dependencies

This module provides FastAPI dependencies that inject use cases
from the DI container into route handlers.
"""

from fastapi import Depends
from typing import Annotated

from .container import container


# ==========================================
# Payment Use Cases
# ==========================================

def get_create_subscription_checkout_use_case():
    """Inject CreateSubscriptionCheckout use case."""
    return container.create_subscription_checkout()


def get_create_credit_purchase_checkout_use_case():
    """Inject CreateCreditPurchaseCheckout use case."""
    return container.create_credit_purchase_checkout()


def get_create_customer_portal_session_use_case():
    """Inject CreateCustomerPortalSession use case."""
    return container.create_customer_portal_session()


def get_cancel_subscription_use_case():
    """Inject CancelSubscription use case."""
    return container.cancel_subscription()


def get_get_checkout_session_use_case():
    """Inject GetCheckoutSession use case."""
    return container.get_checkout_session()


# ==========================================
# Subscription Use Cases
# ==========================================

def get_get_subscription_use_case():
    """Inject GetSubscription use case."""
    return container.get_subscription()


def get_get_credit_balance_use_case():
    """Inject GetCreditBalance use case."""
    return container.get_credit_balance()


def get_check_user_credits_use_case():
    """Inject CheckUserCredits use case."""
    return container.check_user_credits()


def get_consume_credits_use_case():
    """Inject ConsumeCredits use case."""
    return container.consume_credits()


def get_estimate_pages_use_case():
    """Inject EstimatePages use case."""
    return container.estimate_pages()


def get_record_usage_use_case():
    """Inject RecordUsage use case."""
    return container.record_usage()


def get_update_subscription_tier_use_case():
    """Inject UpdateSubscriptionTier use case."""
    return container.update_subscription_tier()


def get_add_bonus_credits_use_case():
    """Inject AddBonusCredits use case."""
    return container.add_bonus_credits()


def get_get_available_plans_use_case():
    """Inject GetAvailablePlans use case."""
    return container.get_available_plans()


def get_get_available_credit_packs_use_case():
    """Inject GetAvailableCreditPacks use case."""
    return container.get_available_credit_packs()


def get_create_checkout_with_validation_use_case():
    """Inject CreateCheckoutWithValidation use case."""
    return container.create_checkout_with_validation()


def get_get_subscription_with_balance_use_case():
    """Inject GetSubscriptionWithBalance use case."""
    return container.get_subscription_with_balance()


# ==========================================
# Credits Use Cases
# ==========================================

def get_get_transaction_history_use_case():
    """Inject GetTransactionHistory use case."""
    return container.get_transaction_history()


# ==========================================
# Payment Use Cases (with validation)
# ==========================================

def get_create_credit_purchase_with_validation_use_case():
    """Inject CreateCreditPurchaseWithValidation use case."""
    return container.create_credit_purchase_with_validation()


def get_create_portal_with_url_use_case():
    """Inject CreatePortalWithUrl use case."""
    return container.create_portal_with_url()


# ==========================================
# User Use Cases
# ==========================================

def get_get_user_profile_use_case():
    """Inject GetUserProfile use case."""
    return container.get_user_profile()


def get_update_user_profile_use_case():
    """Inject UpdateUserProfile use case."""
    return container.update_user_profile()


def get_get_user_stats_use_case():
    """Inject GetUserStats use case."""
    return container.get_user_stats()


def get_delete_user_account_use_case():
    """Inject DeleteUserAccount use case."""
    return container.delete_user_account()


def get_get_current_user_profile_use_case():
    """Inject GetCurrentUserProfile use case."""
    return container.get_current_user_profile()


# ==========================================
# Usage Use Cases
# ==========================================

def get_get_usage_history_use_case():
    """Inject GetUsageHistory use case."""
    return container.get_usage_history()


def get_get_usage_stats_use_case():
    """Inject GetUsageStats use case."""
    return container.get_usage_stats()


# ==========================================
# Type Aliases for Cleaner Route Signatures
# ==========================================

# Payment
CreateSubscriptionCheckoutUseCase = Annotated[callable, Depends(get_create_subscription_checkout_use_case)]
CreateCreditPurchaseCheckoutUseCase = Annotated[callable, Depends(get_create_credit_purchase_checkout_use_case)]
CreateCustomerPortalSessionUseCase = Annotated[callable, Depends(get_create_customer_portal_session_use_case)]
CancelSubscriptionUseCase = Annotated[callable, Depends(get_cancel_subscription_use_case)]
GetCheckoutSessionUseCase = Annotated[callable, Depends(get_get_checkout_session_use_case)]

# Subscription
GetSubscriptionUseCase = Annotated[callable, Depends(get_get_subscription_use_case)]
GetCreditBalanceUseCase = Annotated[callable, Depends(get_get_credit_balance_use_case)]
CheckUserCreditsUseCase = Annotated[callable, Depends(get_check_user_credits_use_case)]
ConsumeCreditsUseCase = Annotated[callable, Depends(get_consume_credits_use_case)]
EstimatePagesUseCase = Annotated[callable, Depends(get_estimate_pages_use_case)]
RecordUsageUseCase = Annotated[callable, Depends(get_record_usage_use_case)]
UpdateSubscriptionTierUseCase = Annotated[callable, Depends(get_update_subscription_tier_use_case)]
AddBonusCreditsUseCase = Annotated[callable, Depends(get_add_bonus_credits_use_case)]
GetAvailablePlansUseCase = Annotated[callable, Depends(get_get_available_plans_use_case)]
GetAvailableCreditPacksUseCase = Annotated[callable, Depends(get_get_available_credit_packs_use_case)]
CreateCheckoutWithValidationUseCase = Annotated[callable, Depends(get_create_checkout_with_validation_use_case)]
GetSubscriptionWithBalanceUseCase = Annotated[callable, Depends(get_get_subscription_with_balance_use_case)]

# Credits
GetTransactionHistoryUseCase = Annotated[callable, Depends(get_get_transaction_history_use_case)]

# Payment (with validation)
CreateCreditPurchaseWithValidationUseCase = Annotated[callable, Depends(get_create_credit_purchase_with_validation_use_case)]
CreatePortalWithUrlUseCase = Annotated[callable, Depends(get_create_portal_with_url_use_case)]

# User
GetUserProfileUseCase = Annotated[callable, Depends(get_get_user_profile_use_case)]
UpdateUserProfileUseCase = Annotated[callable, Depends(get_update_user_profile_use_case)]
GetUserStatsUseCase = Annotated[callable, Depends(get_get_user_stats_use_case)]
DeleteUserAccountUseCase = Annotated[callable, Depends(get_delete_user_account_use_case)]
GetCurrentUserProfileUseCase = Annotated[callable, Depends(get_get_current_user_profile_use_case)]

# Usage
GetUsageHistoryUseCase = Annotated[callable, Depends(get_get_usage_history_use_case)]
GetUsageStatsUseCase = Annotated[callable, Depends(get_get_usage_stats_use_case)]

