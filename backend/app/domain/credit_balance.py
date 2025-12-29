"""Credit balance domain entity."""

from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class CreditBalance:
    """Credit balance entity with domain logic."""
    id: str
    user_id: str
    monthly_quota: int
    monthly_used: int
    bonus_credits: int
    total_lifetime_pages: int
    monthly_reset_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    @property
    def monthly_remaining(self) -> int:
        """Calculate remaining monthly credits."""
        return max(0, self.monthly_quota - self.monthly_used)
    
    @property
    def total_available(self) -> int:
        """Calculate total available credits."""
        return self.monthly_remaining + self.bonus_credits
    
    def update_quota(self, new_quota: int) -> None:
        """
        Update monthly quota with validation.
        
        Domain logic: Quota must be non-negative.
        """
        if new_quota < 0:
            raise ValueError(f"Quota cannot be negative: {new_quota}")
        
        self.monthly_quota = new_quota
    
    def reset_monthly_usage(self) -> None:
        """
        Reset monthly usage counter.
        
        Domain logic: Called at the start of a new billing period.
        """
        self.monthly_used = 0
    
    def add_bonus_credits(self, pages: int) -> None:
        """
        Add bonus credits with validation.
        
        Domain logic: Pages must be positive.
        """
        if pages <= 0:
            raise ValueError(f"Pages must be positive: {pages}")
        
        self.bonus_credits += pages
    
    @classmethod
    def from_dict(cls, data: dict) -> "CreditBalance":
        """Create CreditBalance from database record."""
        return cls(
            id=data["id"],
            user_id=data["user_id"],
            monthly_quota=data["monthly_quota"],
            monthly_used=data["monthly_used"],
            bonus_credits=data["bonus_credits"],
            total_lifetime_pages=data["total_lifetime_pages"],
            monthly_reset_at=data.get("monthly_reset_at"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at")
        )

