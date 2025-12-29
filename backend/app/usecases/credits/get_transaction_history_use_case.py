"""Get transaction history use case - Clean Architecture with full DI."""

from ...domain.interfaces.credit_transaction_repository_interface import CreditTransactionRepositoryInterface
from .dtos import TransactionHistoryInput, TransactionHistoryOutput, TransactionData


def execute(
    input: TransactionHistoryInput,
    credit_transaction_repository: CreditTransactionRepositoryInterface,
) -> TransactionHistoryOutput:
    """
    Get user's credit transaction history with pagination.
    
    Args:
        input: TransactionHistoryInput with user ID and pagination
        credit_transaction_repository: Credit transaction repository (injected)
        
    Returns:
        TransactionHistoryOutput with transactions and total count
    """
    # Get transactions from repository
    transaction_entities, total_count = credit_transaction_repository.get_transactions_by_user_id(
        input.user_id,
        limit=input.limit,
        offset=input.offset
    )
    
    # Map domain entities to DTOs
    transactions = []
    for entity in transaction_entities:
        transactions.append(TransactionData(
            transaction_id=entity.id,
            user_id=entity.user_id,
            transaction_type=entity.transaction_type,
            pages=entity.pages,
            description=entity.description or "",
            stripe_payment_id=entity.stripe_payment_id,
            created_at=entity.created_at
        ))
    
    return TransactionHistoryOutput(
        transactions=transactions,
        total_count=total_count
    )
