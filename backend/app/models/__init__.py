"""Application models - Pydantic schemas for API requests/responses."""

# Enums
from .enums import (
    SubscriptionTier,
    SubscriptionStatus,
    TransactionType,
    SupportedLanguage,
)

# OCR models
from .ocr import (
    LayoutBlock,
    WordMapping,
    ProcessImageRequest,
    ProcessImageResponse,
    ErrorResponse,
    LanguageInfo,
    LanguagesResponse,
    HealthResponse,
)

# User models
from .user import (
    UserProfile,
    UserStats,
    UpdateProfileRequest,
)

# Subscription models
from .subscription import (
    SubscriptionPlan,
    PlansResponse,
    SubscriptionInfo,
    SubscriptionResponse,
)

# Credit models
from .credit import (
    CreditBalance,
    CreditPack,
    CreditPacksResponse,
    CreditTransaction,
    TransactionHistoryResponse,
)

# Usage models
from .usage import (
    UsageRecord,
    UsageHistoryResponse,
    UsageStatsResponse,
)

# Payment models
from .payment import (
    CheckoutRequest,
    CheckoutResponse,
    PortalResponse,
    QuotaExceededResponse,
)

__all__ = [
    # Enums
    "SubscriptionTier",
    "SubscriptionStatus",
    "TransactionType",
    "SupportedLanguage",
    # OCR
    "LayoutBlock",
    "WordMapping",
    "ProcessImageRequest",
    "ProcessImageResponse",
    "ErrorResponse",
    "LanguageInfo",
    "LanguagesResponse",
    "HealthResponse",
    # User
    "UserProfile",
    "UserStats",
    "UpdateProfileRequest",
    # Subscription
    "SubscriptionPlan",
    "PlansResponse",
    "SubscriptionInfo",
    "SubscriptionResponse",
    # Credit
    "CreditBalance",
    "CreditPack",
    "CreditPacksResponse",
    "CreditTransaction",
    "TransactionHistoryResponse",
    # Usage
    "UsageRecord",
    "UsageHistoryResponse",
    "UsageStatsResponse",
    # Payment
    "CheckoutRequest",
    "CheckoutResponse",
    "PortalResponse",
    "QuotaExceededResponse",
]

