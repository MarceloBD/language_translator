"""
Dependency Injection Container

This module configures all dependencies for the application using
dependency-injector. This provides:

1. Single source of truth for all dependencies
2. Easy testing (swap implementations)
3. Clear dependency graph
4. Lazy initialization
5. Singleton management
"""

from dependency_injector import containers, providers

from .config import get_settings
from .database import get_supabase_admin

# Repositories
from .repositories import (
    users_repository,
    subscriptions_repository,
    credit_balances_repository,
    credit_transactions_repository,
    usage_records_repository,
)

# Infrastructure
from .infrastructure.gateways import StripeGateway, OpenAIGateway

# Use cases
from .usecases import payment, subscription, user, credits, usage, ocr


class _Container(containers.DeclarativeContainer):
    """Application dependency injection container.
    
    This class is private (prefixed with _) to prevent direct instantiation.
    Use the pre-configured `container` instance instead.
    """

    # Configuration
    config = providers.Singleton(get_settings)

    # ==========================================
    # Infrastructure (Gateways)
    # ==========================================
    payment_gateway = providers.Singleton(
        StripeGateway,
        api_key=config.provided.stripe_secret_key,
    )
    
    llm_gateway = providers.Singleton(
        OpenAIGateway,
        api_key=config.provided.openai_api_key,
        model="gpt-4o-mini",
        temperature=0,
    )

    # ==========================================
    # Repositories (as Singletons)
    # ==========================================
    users_repo = providers.Singleton(lambda: repositories.users_repository)
    subscriptions_repo = providers.Singleton(lambda: repositories.subscriptions_repository)
    credit_balances_repo = providers.Singleton(lambda: repositories.credit_balances_repository)
    credit_transactions_repo = providers.Singleton(lambda: repositories.credit_transactions_repository)
    usage_records_repo = providers.Singleton(lambda: repositories.usage_records_repository)

    # ==========================================
    # Payment Use Cases
    # ==========================================
    create_subscription_checkout = providers.Callable(
        payment.create_subscription_checkout,
    )

    create_credit_purchase_checkout = providers.Callable(
        payment.create_credit_purchase_checkout,
    )

    create_customer_portal_session = providers.Callable(
        payment.create_customer_portal_session,
    )

    cancel_subscription = providers.Callable(
        payment.cancel_subscription,
    )

    get_checkout_session = providers.Callable(
        payment.get_checkout_session,
    )

    # ==========================================
    # Subscription Use Cases (with DI)
    # ==========================================
    get_subscription = providers.Callable(
        subscription.get_subscription,
    )

    get_credit_balance = providers.Callable(
        subscription.get_credit_balance,
    )

    check_user_credits = providers.Callable(
        subscription.check_user_credits,
    )

    consume_credits = providers.Callable(
        subscription.consume_credits,
    )

    estimate_pages = providers.Callable(
        subscription.estimate_pages,
    )

    record_usage = providers.Callable(
        subscription.record_usage,
    )

    # Use cases with repository injection
    update_subscription_tier = providers.Callable(
        subscription.update_subscription_tier,
        subscription_repository=providers.Object(repositories.subscriptions_repository),
        credit_balance_repository=providers.Object(repositories.credit_balances_repository),
    )

    add_bonus_credits = providers.Callable(
        subscription.add_bonus_credits,
        credit_balance_repository=providers.Object(repositories.credit_balances_repository),
        credit_transaction_repository=providers.Object(repositories.credit_transactions_repository),
    )

    get_available_plans = providers.Callable(
        subscription.get_available_plans,
    )

    get_available_credit_packs = providers.Callable(
        subscription.get_available_credit_packs,
    )

    create_checkout_with_validation = providers.Callable(
        subscription.create_checkout_with_validation,
    )

    get_subscription_with_balance = providers.Callable(
        subscription.get_subscription_with_balance,
    )

    # ==========================================
    # Credits Use Cases (with DI)
    # ==========================================
    get_transaction_history = providers.Callable(
        credits.get_transaction_history,
        credit_transaction_repository=providers.Object(repositories.credit_transactions_repository),
    )

    # ==========================================
    # Payment Use Cases (with validation)
    # ==========================================
    create_credit_purchase_with_validation = providers.Callable(
        payment.create_credit_purchase_with_validation,
    )

    create_portal_with_url = providers.Callable(
        payment.create_portal_with_url,
    )

    # ==========================================
    # User Use Cases (with DI)
    # ==========================================
    get_user_profile = providers.Callable(
        user.get_user_profile,
    )

    update_user_profile = providers.Callable(
        user.update_user_profile,
        user_repository=providers.Object(repositories.users_repository),
    )

    get_user_stats = providers.Callable(
        user.get_user_stats,
    )

    delete_user_account = providers.Callable(
        user.delete_user_account,
    )

    get_current_user_profile = providers.Callable(
        user.get_current_user_profile,
    )

    # ==========================================
    # Usage Use Cases
    # ==========================================
    get_usage_history = providers.Callable(
        usage.get_usage_history,
    )

    get_usage_stats = providers.Callable(
        usage.get_usage_stats,
    )


# Global container instance (singleton)
container = _Container()

# Only export the container instance, not the class
__all__ = ["container"]

