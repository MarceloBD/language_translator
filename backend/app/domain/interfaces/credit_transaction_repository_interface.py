"""Credit transaction repository interface."""

from typing import Protocol, List, Tuple
from ..credit_transaction import CreditTransaction


class CreditTransactionRepositoryInterface(Protocol):
    """Repository interface for CreditTransaction aggregate."""
    
    def get_transaction_by_id(self, transaction_id: str) -> CreditTransaction:
        """Get transaction by ID."""
        ...
    
    def get_transactions_by_user_id(
        self,
        user_id: str,
        limit: int = 50,
        offset: int = 0
    ) -> Tuple[List[CreditTransaction], int]:
        """Get transactions for user with pagination."""
        ...
    
    def create_transaction(
        self,
        user_id: str,
        transaction_type: str,
        pages: int,
        description: str,
        stripe_payment_id: str = None
    ) -> CreditTransaction:
        """Create new transaction."""
        ...

