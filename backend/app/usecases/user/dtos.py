"""User use case DTOs - Framework-independent data transfer objects."""

from dataclasses import dataclass
from typing import Optional
from datetime import datetime


# ==========================================
# Get User Profile
# ==========================================

@dataclass
class GetUserProfileInput:
    """Input for getting user profile."""
    user_id: str


@dataclass
class UserProfileData:
    """User profile data DTO."""
    user_id: str
    email: str
    full_name: Optional[str]
    avatar_url: Optional[str]
    created_at: datetime
    updated_at: datetime


@dataclass
class GetUserProfileOutput:
    """Output with user profile."""
    profile: UserProfileData


# ==========================================
# Update User Profile
# ==========================================

@dataclass
class UpdateUserProfileInput:
    """Input for updating user profile."""
    user_id: str
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None


@dataclass
class UpdateUserProfileOutput:
    """Output with updated profile."""
    profile: UserProfileData


# ==========================================
# Get User Stats
# ==========================================

@dataclass
class GetUserStatsInput:
    """Input for getting user stats."""
    user_id: str


@dataclass
class UserStatsData:
    """User statistics data DTO."""
    total_pages_this_month: int
    total_pages_lifetime: int
    subscription_tier: str
    subscription_status: str
    monthly_quota: int
    bonus_credits: int


@dataclass
class GetUserStatsOutput:
    """Output with user statistics."""
    stats: UserStatsData


# ==========================================
# Delete User Account
# ==========================================

@dataclass
class DeleteUserAccountInput:
    """Input for deleting user account."""
    user_id: str


@dataclass
class DeleteUserAccountOutput:
    """Output with deletion result."""
    success: bool
    message: str

