"""
Get current user profile use case.

This use case extracts user profile from authenticated user context.
"""

from typing import Optional
from ...models import UserProfile


def execute(user_id: str, email: str, full_name: Optional[str], avatar_url: Optional[str]) -> UserProfile:
    """
    Get the current authenticated user's profile.
    
    This encapsulates the logic of building a UserProfile from
    authenticated user data.
    
    Args:
        user_id: The user's UUID
        email: User's email
        full_name: User's full name (optional)
        avatar_url: User's avatar URL (optional)
        
    Returns:
        UserProfile model
    """
    return UserProfile(
        user_id=user_id,
        email=email,
        full_name=full_name,
        avatar_url=avatar_url
    )

