from typing import List, Optional
from pydantic import BaseModel, Field, EmailStr
from datetime import datetime
from enum import Enum


# ============================================
# ENUMS
# ============================================

class SubscriptionTier(str, Enum):
    FREE = "free"
    BASIC = "basic"
    PRO = "pro"


class SubscriptionStatus(str, Enum):
    ACTIVE = "active"
    CANCELED = "canceled"
    PAST_DUE = "past_due"
    TRIALING = "trialing"


class TransactionType(str, Enum):
    SUBSCRIPTION_QUOTA = "subscription_quota"
    CREDIT_PURCHASE = "credit_purchase"
    USAGE = "usage"
    REFUND = "refund"
    BONUS = "bonus"


# ============================================
# OCR MODELS (existing)
# ============================================

class LayoutBlock(BaseModel):
    """Represents a layout block in the document."""
    block_type: str = Field(..., description="Block type: title, paragraph, or list")
    content: str = Field(..., description="Text content of the block")
    translated_content: Optional[str] = Field(None, description="Translated content")


class WordMapping(BaseModel):
    """Maps an original word to its translation."""
    original: str = Field(..., description="Original word")
    translated: str = Field(..., description="Translated word")
    position: int = Field(..., description="Position in the text")


class ProcessImageRequest(BaseModel):
    """Request model for image processing (used for JSON body requests)."""
    target_language: str = Field(default="en", description="Target language ISO code")


class ProcessImageResponse(BaseModel):
    """Response model for processed image."""
    success: bool = Field(..., description="Whether processing was successful")
    original_text: str = Field(..., description="Original extracted text")
    cleaned_text: str = Field(..., description="Cleaned OCR text")
    translated_text: str = Field(..., description="Full translated text")
    source_language: str = Field(..., description="Detected source language")
    target_language: str = Field(..., description="Target translation language")
    layout_blocks: List[LayoutBlock] = Field(default_factory=list, description="Structured layout blocks")
    word_mappings: List[WordMapping] = Field(default_factory=list, description="Word-level translations")
    ocr_quality: float = Field(..., description="OCR quality score 0-1")
    translation_confidence: float = Field(..., description="Translation confidence score 0-1")
    html_output: str = Field(default="", description="Rendered HTML output")
    # New fields for quota tracking
    pages_used: int = Field(default=1, description="Number of pages consumed")
    remaining_credits: Optional[int] = Field(None, description="Remaining credits after this request")


class ErrorResponse(BaseModel):
    """Error response model."""
    success: bool = Field(default=False)
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")


class LanguageInfo(BaseModel):
    """Information about a supported language."""
    code: str = Field(..., description="ISO 639-1 language code")
    name: str = Field(..., description="Language name in English")
    native_name: str = Field(..., description="Language name in native language")


class LanguagesResponse(BaseModel):
    """Response model for available languages."""
    languages: List[LanguageInfo] = Field(..., description="List of supported languages")


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(..., description="Service status")
    tesseract_available: bool = Field(..., description="Whether Tesseract OCR is available")
    openai_configured: bool = Field(..., description="Whether OpenAI API key is configured")
    supabase_connected: bool = Field(default=False, description="Whether Supabase is connected")
    stripe_configured: bool = Field(default=False, description="Whether Stripe is configured")


# ============================================
# USER MODELS
# ============================================

class UserProfile(BaseModel):
    """User profile information."""
    user_id: str = Field(..., description="User UUID")
    email: str = Field(..., description="User email")
    full_name: Optional[str] = Field(None, description="Display name")
    avatar_url: Optional[str] = Field(None, description="Profile picture URL")
    created_at: Optional[str] = Field(None, description="Account creation date")


class UserStats(BaseModel):
    """User usage statistics."""
    subscription_tier: str = Field(..., description="Current subscription tier")
    subscription_status: str = Field(..., description="Subscription status")
    monthly_quota: int = Field(..., description="Monthly page quota")
    monthly_used: int = Field(..., description="Pages used this month")
    bonus_credits: int = Field(..., description="Additional credits purchased")
    total_available: int = Field(..., description="Total available credits")
    total_lifetime_pages: int = Field(..., description="Total pages translated ever")
    recent_translations: int = Field(..., description="Translations in last 30 days")


class UpdateProfileRequest(BaseModel):
    """Request to update user profile."""
    full_name: Optional[str] = Field(None, description="New display name")
    avatar_url: Optional[str] = Field(None, description="New avatar URL")


# ============================================
# SUBSCRIPTION MODELS
# ============================================

class SubscriptionPlan(BaseModel):
    """Subscription plan details."""
    tier: SubscriptionTier = Field(..., description="Plan tier")
    name: str = Field(..., description="Plan display name")
    monthly_pages: int = Field(..., description="Monthly page quota")
    price_cents: int = Field(..., description="Monthly price in cents")
    price_display: str = Field(..., description="Formatted price string")
    features: List[str] = Field(default_factory=list, description="Plan features")


class PlansResponse(BaseModel):
    """Response with available plans."""
    plans: List[SubscriptionPlan] = Field(..., description="Available subscription plans")


class SubscriptionInfo(BaseModel):
    """User's subscription information."""
    tier: SubscriptionTier = Field(..., description="Current tier")
    status: SubscriptionStatus = Field(..., description="Subscription status")
    stripe_customer_id: Optional[str] = Field(None, description="Stripe customer ID")
    current_period_start: Optional[str] = Field(None, description="Period start date")
    current_period_end: Optional[str] = Field(None, description="Period end date")
    cancel_at_period_end: bool = Field(default=False, description="Will cancel at period end")


class SubscriptionResponse(BaseModel):
    """Full subscription response with balance."""
    subscription: SubscriptionInfo = Field(..., description="Subscription details")
    balance: "CreditBalance" = Field(..., description="Credit balance")


# ============================================
# CREDIT MODELS
# ============================================

class CreditBalance(BaseModel):
    """User's credit balance."""
    monthly_quota: int = Field(..., description="Monthly page quota from subscription")
    monthly_used: int = Field(..., description="Pages used this month")
    monthly_remaining: int = Field(..., description="Remaining monthly pages")
    bonus_credits: int = Field(..., description="Additional purchased credits")
    total_available: int = Field(..., description="Total available credits")
    monthly_reset_at: Optional[str] = Field(None, description="When monthly quota resets")


class CreditPack(BaseModel):
    """Credit pack for purchase."""
    pack_id: str = Field(..., description="Pack identifier")
    name: str = Field(..., description="Pack display name")
    pages: int = Field(..., description="Number of pages")
    price_cents: int = Field(..., description="Price in cents")
    price_display: str = Field(..., description="Formatted price string")


class CreditPacksResponse(BaseModel):
    """Response with available credit packs."""
    packs: List[CreditPack] = Field(..., description="Available credit packs")


class CreditTransaction(BaseModel):
    """Credit transaction record."""
    transaction_id: str = Field(..., description="Transaction UUID")
    transaction_type: TransactionType = Field(..., description="Type of transaction")
    pages: int = Field(..., description="Pages (negative for usage)")
    amount_cents: Optional[int] = Field(None, description="Amount in cents if payment")
    description: str = Field(..., description="Transaction description")
    created_at: str = Field(..., description="Transaction timestamp")


class TransactionHistoryResponse(BaseModel):
    """Response with transaction history."""
    transactions: List[CreditTransaction] = Field(..., description="Transaction list")
    total_count: int = Field(..., description="Total number of transactions")


# ============================================
# USAGE MODELS
# ============================================

class UsageRecord(BaseModel):
    """Single usage record."""
    record_id: str = Field(..., description="Record UUID")
    pages_used: int = Field(..., description="Pages consumed")
    source_language: Optional[str] = Field(None, description="Source language")
    target_language: Optional[str] = Field(None, description="Target language")
    ocr_quality: Optional[float] = Field(None, description="OCR quality score")
    translation_confidence: Optional[float] = Field(None, description="Translation confidence")
    original_text_preview: Optional[str] = Field(None, description="First 500 chars of original")
    translated_text_preview: Optional[str] = Field(None, description="First 500 chars of translation")
    created_at: str = Field(..., description="Usage timestamp")


class UsageHistoryResponse(BaseModel):
    """Response with usage history."""
    records: List[UsageRecord] = Field(..., description="Usage records")
    total_count: int = Field(..., description="Total number of records")


class UsageStatsResponse(BaseModel):
    """Usage statistics summary."""
    total_pages_this_month: int = Field(..., description="Pages used this month")
    total_pages_lifetime: int = Field(..., description="Total pages ever")
    total_translations: int = Field(..., description="Number of translations")
    most_used_target_language: Optional[str] = Field(None, description="Most common target")
    average_ocr_quality: Optional[float] = Field(None, description="Average OCR quality")


# ============================================
# PAYMENT MODELS
# ============================================

class CheckoutRequest(BaseModel):
    """Request to create checkout session."""
    plan: Optional[SubscriptionTier] = Field(None, description="Plan to subscribe to")
    credit_pack: Optional[str] = Field(None, description="Credit pack to purchase")


class CheckoutResponse(BaseModel):
    """Response with checkout URL."""
    checkout_url: str = Field(..., description="Stripe checkout URL")
    session_id: str = Field(..., description="Stripe session ID")


class PortalResponse(BaseModel):
    """Response with customer portal URL."""
    portal_url: str = Field(..., description="Stripe customer portal URL")


class QuotaExceededResponse(BaseModel):
    """Response when quota is exceeded."""
    error: str = Field(default="Quota exceeded")
    message: str = Field(..., description="Human-readable message")
    current_balance: CreditBalance = Field(..., description="Current credit balance")
    upgrade_options: List[SubscriptionPlan] = Field(..., description="Available upgrades")
    credit_packs: List[CreditPack] = Field(..., description="Available credit packs")


# Update forward references
SubscriptionResponse.model_rebuild()
