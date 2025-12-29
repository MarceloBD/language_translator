"""Get checkout session use case - Clean Architecture compliant."""

from ...infrastructure.interfaces.payment_gateway import PaymentGatewayInterface
from ...domain import PaymentFailedError
from ..common import Result, Success, Failure
from .dtos import GetCheckoutSessionInput, GetCheckoutSessionOutput


def execute(
    input: GetCheckoutSessionInput,
    payment_gateway: PaymentGatewayInterface,
) -> Result[GetCheckoutSessionOutput, PaymentFailedError]:
    """
    Get checkout session details.
    
    Args:
        input: Input DTO with session ID
        payment_gateway: Payment gateway interface (injected)
        
    Returns:
        Result with session details or error
    """
    try:
        session = payment_gateway.get_checkout_session(input.session_id)
        
        return Success(GetCheckoutSessionOutput(
            session_id=session.get("id"),
            customer_id=session.get("customer"),
            payment_status=session.get("payment_status"),
            status=session.get("status"),
            metadata=session.get("metadata", {}),
        ))
        
    except Exception as e:
        return Failure(PaymentFailedError(f"Failed to get checkout session: {str(e)}"))
