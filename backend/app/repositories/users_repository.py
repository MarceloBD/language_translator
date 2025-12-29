"""
User repository - Data access layer for users table
"""

from typing import Optional, List
from ..database import get_supabase_admin
from ..domain import User


def get_user_by_id(user_id: str) -> Optional[User]:
    """
    Get user by ID.
    
    Args:
        user_id: User UUID
        
    Returns:
        User entity or None
    """
    supabase = get_supabase_admin()
    response = supabase.table("users").select("*").eq("id", user_id).single().execute()
    
    if not response.data:
        return None
    
    return User.from_dict(response.data)


def create_user(user_id: str, email: str, full_name: Optional[str] = None, avatar_url: Optional[str] = None) -> Optional[User]:
    """
    Create a new user.
    
    Args:
        user_id: User UUID
        email: User email
        full_name: Display name
        avatar_url: Profile picture URL
        
    Returns:
        Created User entity
    """
    supabase = get_supabase_admin()
    response = supabase.table("users").insert({
        "id": user_id,
        "email": email,
        "full_name": full_name,
        "avatar_url": avatar_url
    }).execute()
    
    if not response.data:
        return None
    
    return User.from_dict(response.data[0])


def update_user(user: User) -> Optional[User]:
    """
    Update user entity in database.
    
    Args:
        user: User entity to update
        
    Returns:
        Updated User entity
    """
    supabase = get_supabase_admin()
    
    # Convert entity to dict for update
    update_data = {
        "full_name": user.full_name,
        "avatar_url": user.avatar_url,
    }
    
    response = supabase.table("users").update(update_data).eq("id", user.id).execute()
    
    if not response.data:
        return None
    
    return User.from_dict(response.data[0])


def delete_user(user_id: str) -> bool:
    """
    Delete a user.
    
    Args:
        user_id: User UUID
        
    Returns:
        True if successful
    """
    supabase = get_supabase_admin()
    try:
        supabase.table("users").delete().eq("id", user_id).execute()
        return True
    except Exception:
        return False

