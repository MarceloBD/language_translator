"""Add bonus credits use case - Clean Architecture with full DI."""

from ...domain import InsufficientCreditsError
from ...domain.interfaces.credit_balance_repository_interface import CreditBalanceRepositoryInterface
from ...domain.interfaces.credit_transaction_repository_interface import CreditTransactionRepositoryInterface
from ..common import Result, Success, Failure
from .dtos import AddBonusCreditsInput, AddBonusCreditsOutput


def execute(
    input: AddBonusCreditsInput,
    credit_balance_repository: CreditBalanceRepositoryInterface,
    credit_transaction_repository: CreditTransactionRepositoryInterface,
) -> Result[AddBonusCreditsOutput, InsufficientCreditsError]:
    """
    Add bonus credits to user's account.
    
    Args:
        input: Input DTO with user ID, pages, description, and optional payment ID
        credit_balance_repository: Credit balance repository (injected)
        credit_transaction_repository: Credit transaction repository (injected)
        
    Returns:
        Result with new bonus credit balance, or error
    """
    try:
        # Get credit balance entity
        balance = credit_balance_repository.get_balance_by_user_id(input.user_id)
        if not balance:
            return Failure(InsufficientCreditsError(input.pages, 0))
        
        # Add bonus credits in domain entity (with validation)
        balance.add_bonus_credits(input.pages)
        
        # Persist updated entity
        updated_balance = credit_balance_repository.update_balance(balance)
        if not updated_balance:
            return Failure(InsufficientCreditsError(input.pages, 0))
        
        # Record transaction
        credit_transaction_repository.create_transaction(
            user_id=input.user_id,
            transaction_type="credit_purchase",
            pages=input.pages,
            description=input.description,
            stripe_payment_id=input.stripe_payment_id,
        )
        
        return Success(AddBonusCreditsOutput(
            success=True,
            new_bonus_credits=updated_balance.bonus_credits,
        ))
        
    except ValueError as e:
        return Failure(InsufficientCreditsError(input.pages, 0))
    except Exception as e:
        return Failure(InsufficientCreditsError(input.pages, 0))
