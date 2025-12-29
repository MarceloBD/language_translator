"""Credit and transaction related models."""

from typing import List, Optional
from pydantic import BaseModel, Field

from .enums import TransactionType


class CreditBalance(BaseModel):
    """User's credit balance."""
    monthly_quota: int = Field(..., ge=0, description="Monthly page quota from subscription")
    monthly_used: int = Field(..., ge=0, description="Pages used this month")
    monthly_remaining: int = Field(..., ge=0, description="Remaining monthly pages")
    bonus_credits: int = Field(..., ge=0, description="Additional purchased credits")
    total_available: int = Field(..., ge=0, description="Total available credits")
    monthly_reset_at: Optional[str] = Field(None, description="When monthly quota resets")


class CreditPack(BaseModel):
    """Credit pack for purchase."""
    pack_id: str = Field(..., min_length=1, max_length=50, description="Pack identifier")
    name: str = Field(..., min_length=1, max_length=100, description="Pack display name")
    pages: int = Field(..., ge=1, le=100000, description="Number of pages")
    price_cents: int = Field(..., ge=0, le=10000000, description="Price in cents")
    price_display: str = Field(..., min_length=1, max_length=20, description="Formatted price string")


class CreditPacksResponse(BaseModel):
    """Response with available credit packs."""
    packs: List[CreditPack] = Field(..., description="Available credit packs")


class CreditTransaction(BaseModel):
    """Credit transaction record."""
    transaction_id: str = Field(..., description="Transaction UUID")
    transaction_type: TransactionType = Field(..., description="Type of transaction")
    pages: int = Field(..., description="Pages (negative for usage)")
    amount_cents: Optional[int] = Field(None, ge=0, description="Amount in cents if payment")
    description: str = Field(..., min_length=1, max_length=500, description="Transaction description")
    created_at: str = Field(..., description="Transaction timestamp")


class TransactionHistoryResponse(BaseModel):
    """Response with transaction history."""
    transactions: List[CreditTransaction] = Field(..., description="Transaction list")
    total_count: int = Field(..., ge=0, description="Total number of transactions")

