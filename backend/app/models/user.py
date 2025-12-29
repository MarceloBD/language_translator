"""User related models."""

from typing import Optional
from pydantic import BaseModel, Field, EmailStr, HttpUrl, field_validator


class UserProfile(BaseModel):
    """User profile information."""
    user_id: str = Field(..., description="User UUID")
    email: EmailStr = Field(..., description="User email")
    full_name: Optional[str] = Field(None, min_length=1, max_length=100, description="Display name")
    avatar_url: Optional[HttpUrl] = Field(None, description="Profile picture URL")
    created_at: Optional[str] = Field(None, description="Account creation date")


class UserStats(BaseModel):
    """User usage statistics."""
    subscription_tier: str = Field(..., description="Current subscription tier")
    subscription_status: str = Field(..., description="Subscription status")
    monthly_quota: int = Field(..., ge=0, description="Monthly page quota")
    monthly_used: int = Field(..., ge=0, description="Pages used this month")
    bonus_credits: int = Field(..., ge=0, description="Additional credits purchased")
    total_available: int = Field(..., ge=0, description="Total available credits")
    total_lifetime_pages: int = Field(..., ge=0, description="Total pages translated ever")
    recent_translations: int = Field(..., ge=0, description="Translations in last 30 days")


class UpdateProfileRequest(BaseModel):
    """Request to update user profile."""
    full_name: Optional[str] = Field(
        None,
        min_length=1,
        max_length=100,
        description="New display name"
    )
    avatar_url: Optional[HttpUrl] = Field(None, description="New avatar URL")
    
    @field_validator('full_name')
    @classmethod
    def validate_full_name(cls, value: Optional[str]) -> Optional[str]:
        """Validate and sanitize full name."""
        if value:
            # Trim whitespace
            value = value.strip()
            # Check for empty after trim
            if not value:
                raise ValueError("Full name cannot be empty or only whitespace")
        return value

