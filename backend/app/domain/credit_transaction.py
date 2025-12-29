"""Credit transaction domain entity."""

from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class CreditTransaction:
    """Credit transaction entity."""
    id: str
    user_id: str
    transaction_type: str  # 'subscription_quota', 'credit_purchase', 'usage', 'refund', 'bonus'
    pages: int
    amount_cents: Optional[int] = None
    stripe_payment_intent_id: Optional[str] = None
    description: Optional[str] = None
    created_at: Optional[datetime] = None
    
    @classmethod
    def from_dict(cls, data: dict) -> "CreditTransaction":
        """Create CreditTransaction from database record."""
        return cls(
            id=data["id"],
            user_id=data["user_id"],
            transaction_type=data["transaction_type"],
            pages=data["pages"],
            amount_cents=data.get("amount_cents"),
            stripe_payment_intent_id=data.get("stripe_payment_intent_id"),
            description=data.get("description"),
            created_at=data.get("created_at")
        )

