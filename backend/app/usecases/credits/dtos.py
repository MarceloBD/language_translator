"""Credits use case DTOs - Framework-independent data transfer objects."""

from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime


# ==========================================
# Get Transaction History
# ==========================================

@dataclass
class TransactionHistoryInput:
    """Input for getting transaction history."""
    user_id: str
    limit: int = 50
    offset: int = 0


@dataclass
class TransactionData:
    """Transaction data DTO."""
    transaction_id: str
    user_id: str
    transaction_type: str
    pages: int
    description: str
    stripe_payment_id: Optional[str]
    created_at: datetime


@dataclass
class TransactionHistoryOutput:
    """Output with transaction list."""
    transactions: List[TransactionData]
    total_count: int

