"""User repository interface."""

from typing import Protocol, Optional
from ..user import User


class UserRepositoryInterface(Protocol):
    """Repository interface for User aggregate."""
    
    def get_user_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID."""
        ...
    
    def update_user(self, user: User) -> Optional[User]:
        """Update user with domain entity."""
        ...
    
    def delete_user(self, user_id: str) -> bool:
        """Delete user."""
        ...

