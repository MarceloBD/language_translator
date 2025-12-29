"""Payment use case DTOs - Framework-independent data transfer objects."""

from dataclasses import dataclass
from typing import Optional


# ==========================================
# Create Subscription Checkout
# ==========================================

@dataclass
class CreateSubscriptionCheckoutInput:
    """Input for creating subscription checkout."""
    user_id: str
    email: str
    tier: str  # "basic" or "pro"


@dataclass
class CreateSubscriptionCheckoutOutput:
    """Output with checkout URL and session ID."""
    checkout_url: str
    session_id: str


# ==========================================
# Create Credit Purchase
# ==========================================

@dataclass
class CreateCreditPurchaseInput:
    """Input for creating credit purchase checkout."""
    user_id: str
    email: str
    credit_pack: str  # "standard_pack" or "pro_pack"


@dataclass
class CreateCreditPurchaseOutput:
    """Output with checkout URL and session ID."""
    checkout_url: str
    session_id: str


# ==========================================
# Create Customer Portal
# ==========================================

@dataclass
class CreateCustomerPortalInput:
    """Input for creating customer portal session."""
    user_id: str


@dataclass
class CreateCustomerPortalOutput:
    """Output with portal URL."""
    portal_url: str


# ==========================================
# Cancel Subscription
# ==========================================

@dataclass
class CancelSubscriptionInput:
    """Input for canceling subscription."""
    user_id: str
    immediately: bool = False


@dataclass
class CancelSubscriptionOutput:
    """Output with cancellation result."""
    success: bool
    message: str


# ==========================================
# Get Checkout Session
# ==========================================

@dataclass
class GetCheckoutSessionInput:
    """Input for getting checkout session."""
    session_id: str


@dataclass
class GetCheckoutSessionOutput:
    """Output with session details."""
    session_id: str
    customer_id: Optional[str]
    payment_status: str
    status: str
    metadata: dict

