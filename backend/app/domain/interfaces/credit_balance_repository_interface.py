"""Credit balance repository interface."""

from typing import Protocol, Optional
from ..credit_balance import CreditBalance


class CreditBalanceRepositoryInterface(Protocol):
    """Repository interface for CreditBalance aggregate."""
    
    def get_balance_by_user_id(self, user_id: str) -> Optional[CreditBalance]:
        """Get credit balance by user ID."""
        ...
    
    def create_balance(self, user_id: str, monthly_quota: int) -> Optional[CreditBalance]:
        """Create new credit balance."""
        ...
    
    def update_balance(self, balance: CreditBalance) -> Optional[CreditBalance]:
        """Update credit balance with domain entity."""
        ...
    
    def consume_credits_atomic(self, user_id: str, pages: int) -> bool:
        """Atomically consume credits using database function."""
        ...

