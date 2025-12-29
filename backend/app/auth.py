"""
Authentication middleware and utilities for JWT verification with Supabase.

This is the infrastructure/interface layer for authentication.
All Supabase API calls are delegated to the auth repository (data layer).
"""

from typing import Optional, Annotated
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from pydantic import BaseModel

from .config import get_settings
from .repositories import users_repository, subscriptions_repository
from .repositories.auth_repository import auth_repository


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
    
    This is the infrastructure layer - delegates to repository for data access.
    
    Args:
        token: The JWT token from Authorization header
        
    Returns:
        UserContext if valid, None otherwise
    """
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
        # CLEAN ARCHITECTURE: Delegate to repository (data layer)
        user_data = await auth_repository.verify_user_token(token)
        
        if not user_data:
            return None
        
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
    request: Request,
    credentials: Annotated[Optional[HTTPAuthorizationCredentials], Depends(security)]
) -> UserContext:
    """
    FastAPI dependency to get the current authenticated user.
    
    Also sets request.state.user_id for monitoring/analytics tracking.
    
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
    
    # Set user_id in request state for monitoring/analytics
    request.state.user_id = user.user_id
    
    return user


async def get_optional_user(
    request: Request,
    credentials: Annotated[Optional[HTTPAuthorizationCredentials], Depends(security)]
) -> Optional[UserContext]:
    """
    FastAPI dependency to optionally get the current user.
    Returns None if not authenticated (doesn't raise exception).
    
    Also sets request.state.user_id for monitoring/analytics tracking if user is authenticated.
    """
    if not credentials:
        return None
    
    user = await verify_token(credentials.credentials)
    
    # Set user_id in request state for monitoring/analytics if authenticated
    if user:
        request.state.user_id = user.user_id
    
    return user


async def get_authenticated_user(
    user: Annotated[UserContext, Depends(get_current_user)]
) -> AuthenticatedUser:
    """
    FastAPI dependency to get full user data from database.
    """
    # Get user profile
    user_entity = users_repository.get_user_by_id(user.user_id)
    
    if not user_entity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User profile not found"
        )
    
    # Get subscription
    subscription = subscriptions_repository.get_subscription_by_user_id(user.user_id)
    
    tier = "free"
    if subscription:
        tier = subscription.tier
    
    return AuthenticatedUser(
        user_id=user.user_id,
        email=user_entity.email or user.email or "",
        full_name=user_entity.full_name,
        avatar_url=user_entity.avatar_url,
        subscription_tier=tier
    )


# Type alias for cleaner dependency injection
CurrentUser = Annotated[UserContext, Depends(get_current_user)]
OptionalUser = Annotated[Optional[UserContext], Depends(get_optional_user)]
FullUser = Annotated[AuthenticatedUser, Depends(get_authenticated_user)]

