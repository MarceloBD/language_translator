"""Get user profile use case."""

from typing import Optional
from ...repositories import users_repository
from ...models import UserProfile


def execute(user_id: str) -> Optional[UserProfile]:
    """
    Get user profile by ID.
    
    Args:
        user_id: The user's UUID
        
    Returns:
        UserProfile if found, None otherwise
    """
    user_entity = users_repository.get_user_by_id(user_id)
    
    if not user_entity:
        return None
    
    return UserProfile(
        user_id=user_entity.id,
        email=user_entity.email,
        full_name=user_entity.full_name,
        avatar_url=user_entity.avatar_url,
        created_at=user_entity.created_at
    )

