"""Cancel subscription use case - Clean Architecture with full DI."""

from ...infrastructure.interfaces.payment_gateway import PaymentGatewayInterface
from ...domain import PaymentFailedError, SubscriptionNotFoundError
from ...domain.interfaces.subscription_repository_interface import SubscriptionRepositoryInterface
from ..common import Result, Success, Failure
from .dtos import CancelSubscriptionInput, CancelSubscriptionOutput


def execute(
    input: CancelSubscriptionInput,
    payment_gateway: PaymentGatewayInterface,
    subscription_repository: SubscriptionRepositoryInterface,
) -> Result[CancelSubscriptionOutput, PaymentFailedError]:
    """
    Cancel a user's subscription.
    
    Args:
        input: Input DTO with user ID and cancellation mode
        payment_gateway: Payment gateway interface (injected)
        subscription_repository: Subscription repository (injected)
        
    Returns:
        Result with success status and message, or error
    """
    try:
        # Get subscription
        subscription = subscription_repository.get_subscription_by_user_id(input.user_id)
        
        if not subscription or not subscription.stripe_subscription_id:
            return Failure(SubscriptionNotFoundError(input.user_id))
        
        # Cancel subscription via gateway
        success = payment_gateway.cancel_subscription(
            subscription.stripe_subscription_id,
            immediately=input.immediately
        )
        
        if not success:
            return Failure(PaymentFailedError("Failed to cancel subscription"))
        
        # Update domain entity
        subscription.cancel(immediately=input.immediately)
        
        # Persist updated entity
        subscription_repository.update_subscription(subscription)
        
        message = "Subscription canceled immediately" if input.immediately else "Subscription will cancel at period end"
        
        return Success(CancelSubscriptionOutput(
            success=True,
            message=message,
        ))
        
    except Exception as e:
        return Failure(PaymentFailedError(f"Failed to cancel subscription: {str(e)}"))
