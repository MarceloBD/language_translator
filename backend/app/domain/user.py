"""User domain entity."""

from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class User:
    """User entity with domain logic."""
    id: str
    email: str
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def update_profile(
        self,
        full_name: Optional[str] = None,
        avatar_url: Optional[str] = None
    ) -> None:
        """
        Update user profile with validation.
        
        Domain logic: Validates input and updates fields.
        """
        if full_name is not None:
            # Validation: Full name should not be empty if provided
            if full_name.strip() == "":
                raise ValueError("Full name cannot be empty")
            self.full_name = full_name.strip()
        
        if avatar_url is not None:
            # Validation: Avatar URL should be valid if provided
            if avatar_url.strip() == "":
                self.avatar_url = None  # Empty string becomes None
            else:
                self.avatar_url = avatar_url.strip()
    
    @classmethod
    def from_dict(cls, data: dict) -> "User":
        """Create User from database record."""
        return cls(
            id=data["id"],
            email=data["email"],
            full_name=data.get("full_name"),
            avatar_url=data.get("avatar_url"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at")
        )

