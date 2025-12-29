"""Domain exceptions for business rule violations."""


class DomainException(Exception):
    """Base exception for all domain errors."""
    pass


class UserNotFoundError(DomainException):
    """Raised when a user is not found."""
    
    def __init__(self, user_id: str):
        self.user_id = user_id
        super().__init__(f"User not found: {user_id}")


class SubscriptionNotFoundError(DomainException):
    """Raised when a subscription is not found."""
    
    def __init__(self, user_id: str):
        self.user_id = user_id
        super().__init__(f"Subscription not found for user: {user_id}")


class InsufficientCreditsError(DomainException):
    """Raised when user doesn't have enough credits."""
    
    def __init__(self, required: int, available: int):
        self.required = required
        self.available = available
        super().__init__(f"Insufficient credits: need {required}, have {available}")


class InvalidSubscriptionTierError(DomainException):
    """Raised when an invalid subscription tier is provided."""
    
    def __init__(self, tier: str):
        self.tier = tier
        super().__init__(f"Invalid subscription tier: {tier}")


class InvalidCreditPackError(DomainException):
    """Raised when an invalid credit pack is provided."""
    
    def __init__(self, pack_id: str):
        self.pack_id = pack_id
        super().__init__(f"Invalid credit pack: {pack_id}")


class PaymentFailedError(DomainException):
    """Raised when a payment operation fails."""
    
    def __init__(self, reason: str):
        self.reason = reason
        super().__init__(f"Payment failed: {reason}")


class ProfileUpdateFailedError(DomainException):
    """Raised when profile update fails."""
    
    def __init__(self, user_id: str, reason: str):
        self.user_id = user_id
        self.reason = reason
        super().__init__(f"Profile update failed for user {user_id}: {reason}")

