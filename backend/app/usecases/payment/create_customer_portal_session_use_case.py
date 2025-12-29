"""Create customer portal session use case - Clean Architecture with full DI."""

from ...infrastructure.interfaces.payment_gateway import PaymentGatewayInterface
from ...domain import PaymentFailedError, SubscriptionNotFoundError
from ...domain.interfaces.subscription_repository_interface import SubscriptionRepositoryInterface
from ..common import Result, Success, Failure
from .dtos import CreateCustomerPortalInput, CreateCustomerPortalOutput


def execute(
    input: CreateCustomerPortalInput,
    payment_gateway: PaymentGatewayInterface,
    subscription_repository: SubscriptionRepositoryInterface,
    return_url: str,
) -> Result[CreateCustomerPortalOutput, PaymentFailedError]:
    """
    Create a Stripe customer portal session.
    
    Args:
        input: Input DTO with user ID
        payment_gateway: Payment gateway interface (injected)
        subscription_repository: Subscription repository (injected)
        return_url: URL to return to after portal session
        
    Returns:
        Result with portal URL or error
    """
    try:
        # Get subscription to find Stripe customer ID
        subscription = subscription_repository.get_subscription_by_user_id(input.user_id)
        
        if not subscription or not subscription.stripe_customer_id:
            return Failure(SubscriptionNotFoundError(input.user_id))
        
        # Create portal session
        portal_url = payment_gateway.create_customer_portal(
            subscription.stripe_customer_id,
            return_url
        )
        
        return Success(CreateCustomerPortalOutput(portal_url=portal_url))
        
    except Exception as e:
        return Failure(PaymentFailedError(f"Failed to create portal: {str(e)}"))
