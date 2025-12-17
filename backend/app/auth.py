"""
Authentication middleware and utilities for JWT verification with Supabase.
"""

from typing import Optional, Annotated
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from pydantic import BaseModel
import httpx

from .config import get_settings
from .database import get_supabase_admin


# Security scheme for Swagger UI
security = HTTPBearer(auto_error=False)


class UserContext(BaseModel):
    """User context extracted from JWT token."""
    user_id: str
    email: Optional[str] = None
    role: str = "authenticated"
    
    
class AuthenticatedUser(BaseModel):
    """Full user data including database info."""
    user_id: str
    email: str
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None
    subscription_tier: str = "free"
    

async def get_supabase_jwt_secret() -> str:
    """Get the JWT secret from Supabase settings."""
    settings = get_settings()
    # Supabase JWT secret is derived from the project
    # For production, you should store this in environment variables
    # The secret is: your-supabase-jwt-secret (from Supabase dashboard)
    # For now, we'll verify against Supabase API
    return settings.supabase_key  # This is a fallback


async def verify_token(token: str) -> Optional[UserContext]:
    """
    Verify a Supabase JWT token and extract user context.
    
    Args:
        token: The JWT token from Authorization header
        
    Returns:
        UserContext if valid, None otherwise
    """
    settings = get_settings()
    
    try:
        # Decode without verification first to get the header
        unverified = jwt.get_unverified_claims(token)
        
        # Get user ID from token
        user_id = unverified.get("sub")
        email = unverified.get("email")
        role = unverified.get("role", "authenticated")
        
        if not user_id:
            return None
        
        # Verify the token is still valid by checking with Supabase
        # This also handles token refresh scenarios
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{settings.supabase_url}/auth/v1/user",
                headers={
                    "Authorization": f"Bearer {token}",
                    "apikey": settings.supabase_key,
                }
            )
            
            if response.status_code != 200:
                return None
            
            user_data = response.json()
            
            return UserContext(
                user_id=user_data.get("id", user_id),
                email=user_data.get("email", email),
                role=role
            )
            
    except JWTError:
        return None
    except Exception:
        return None


async def get_current_user(
    credentials: Annotated[Optional[HTTPAuthorizationCredentials], Depends(security)]
) -> UserContext:
    """
    FastAPI dependency to get the current authenticated user.
    
    Raises:
        HTTPException: 401 if not authenticated
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user = await verify_token(credentials.credentials)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user


async def get_optional_user(
    credentials: Annotated[Optional[HTTPAuthorizationCredentials], Depends(security)]
) -> Optional[UserContext]:
    """
    FastAPI dependency to optionally get the current user.
    Returns None if not authenticated (doesn't raise exception).
    """
    if not credentials:
        return None
    
    return await verify_token(credentials.credentials)


async def get_authenticated_user(
    user: Annotated[UserContext, Depends(get_current_user)]
) -> AuthenticatedUser:
    """
    FastAPI dependency to get full user data from database.
    """
    supabase = get_supabase_admin()
    
    # Get user profile
    user_response = supabase.table("users").select("*").eq("id", user.user_id).single().execute()
    
    if not user_response.data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User profile not found"
        )
    
    # Get subscription
    sub_response = supabase.table("subscriptions").select("tier").eq("user_id", user.user_id).single().execute()
    
    tier = "free"
    if sub_response.data:
        tier = sub_response.data.get("tier", "free")
    
    user_data = user_response.data
    
    return AuthenticatedUser(
        user_id=user.user_id,
        email=user_data.get("email", user.email or ""),
        full_name=user_data.get("full_name"),
        avatar_url=user_data.get("avatar_url"),
        subscription_tier=tier
    )


# Type alias for cleaner dependency injection
CurrentUser = Annotated[UserContext, Depends(get_current_user)]
OptionalUser = Annotated[Optional[UserContext], Depends(get_optional_user)]
FullUser = Annotated[AuthenticatedUser, Depends(get_authenticated_user)]

