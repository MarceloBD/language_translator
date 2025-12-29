"""Subscription use case DTOs - Framework-independent data transfer objects."""

from dataclasses import dataclass
from typing import Optional, List
from datetime import datetime


# ==========================================
# Get Subscription
# ==========================================

@dataclass
class GetSubscriptionInput:
    """Input for getting subscription."""
    user_id: str


@dataclass
class SubscriptionData:
    """Subscription data DTO."""
    subscription_id: str
    user_id: str
    tier: str
    status: str
    stripe_customer_id: Optional[str]
    stripe_subscription_id: Optional[str]
    current_period_start: Optional[datetime]
    current_period_end: Optional[datetime]
    cancel_at_period_end: bool
    created_at: datetime
    updated_at: datetime


@dataclass
class GetSubscriptionOutput:
    """Output with subscription data."""
    subscription: Optional[SubscriptionData]


# ==========================================
# Get Credit Balance
# ==========================================

@dataclass
class GetCreditBalanceInput:
    """Input for getting credit balance."""
    user_id: str


@dataclass
class CreditBalanceData:
    """Credit balance data DTO."""
    balance_id: str
    user_id: str
    monthly_quota: int
    monthly_used: int
    monthly_remaining: int
    bonus_credits: int
    total_available: int
    total_lifetime_pages: int
    monthly_reset_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime


@dataclass
class GetCreditBalanceOutput:
    """Output with balance data."""
    balance: Optional[CreditBalanceData]


# ==========================================
# Check User Credits
# ==========================================

@dataclass
class CheckUserCreditsInput:
    """Input for checking if user has enough credits."""
    user_id: str
    pages_needed: int


@dataclass
class CheckUserCreditsOutput:
    """Output with check result."""
    has_credits: bool
    available_credits: int
    pages_needed: int


# ==========================================
# Consume Credits
# ==========================================

@dataclass
class ConsumeCreditsInput:
    """Input for consuming credits."""
    user_id: str
    pages: int


@dataclass
class ConsumeCreditsOutput:
    """Output with consumption result."""
    success: bool
    remaining_credits: int


# ==========================================
# Update Subscription Tier
# ==========================================

@dataclass
class UpdateSubscriptionTierInput:
    """Input for updating subscription tier."""
    user_id: str
    new_tier: str


@dataclass
class UpdateSubscriptionTierOutput:
    """Output with update result."""
    success: bool
    new_tier: str
    new_monthly_quota: int


# ==========================================
# Add Bonus Credits
# ==========================================

@dataclass
class AddBonusCreditsInput:
    """Input for adding bonus credits."""
    user_id: str
    pages: int
    description: str
    stripe_payment_id: Optional[str] = None


@dataclass
class AddBonusCreditsOutput:
    """Output with add result."""
    success: bool
    new_bonus_credits: int


# ==========================================
# Record Usage
# ==========================================

@dataclass
class RecordUsageInput:
    """Input for recording usage."""
    user_id: str
    pages_used: int
    source_language: Optional[str]
    target_language: Optional[str]
    ocr_quality: Optional[float]
    translation_confidence: Optional[float]
    original_text_preview: Optional[str]
    translated_text_preview: Optional[str]


@dataclass
class RecordUsageOutput:
    """Output with record result."""
    success: bool
    usage_record_id: str


# ==========================================
# Estimate Pages
# ==========================================

@dataclass
class EstimatePagesInput:
    """Input for estimating pages."""
    text: str


@dataclass
class EstimatePagesOutput:
    """Output with page estimate."""
    estimated_pages: int
    character_count: int


# ==========================================
# Get Available Plans
# ==========================================

@dataclass
class PlanData:
    """Subscription plan data DTO."""
    tier: str
    name: str
    price: float
    monthly_quota: int
    features: List[str]


@dataclass
class GetAvailablePlansOutput:
    """Output with available plans."""
    plans: List[PlanData]


# ==========================================
# Get Available Credit Packs
# ==========================================

@dataclass
class CreditPackData:
    """Credit pack data DTO."""
    pack_id: str
    name: str
    pages: int
    price: float
    price_per_page: float


@dataclass
class GetAvailableCreditPacksOutput:
    """Output with available credit packs."""
    packs: List[CreditPackData]

