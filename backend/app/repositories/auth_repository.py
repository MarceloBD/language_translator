"""
Authentication repository - Data layer for auth operations.
Handles all Supabase authentication API interactions.
"""

from typing import Optional
import httpx
from ..config import get_settings


class AuthRepository:
    """Repository for authentication operations with Supabase."""
    
    @staticmethod
    async def verify_user_token(token: str) -> Optional[dict]:
        """
        Verify a user token with Supabase Auth API.
        
        Args:
            token: JWT token to verify
            
        Returns:
            User data dict if valid, None otherwise
        """
        settings = get_settings()
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{settings.supabase_url}/auth/v1/user",
                    headers={
                        "Authorization": f"Bearer {token}",
                        "apikey": settings.supabase_key,
                    },
                    timeout=5.0  # 5 second timeout
                )
                
                if response.status_code != 200:
                    return None
                
                return response.json()
                
        except httpx.TimeoutException:
            # Log timeout but don't expose details
            return None
        except httpx.HTTPError:
            # Log HTTP error but don't expose details
            return None
        except Exception:
            # Catch any other errors
            return None
    
    @staticmethod
    async def refresh_token(refresh_token: str) -> Optional[dict]:
        """
        Refresh an access token using a refresh token.
        
        Args:
            refresh_token: The refresh token
            
        Returns:
            New token data if successful, None otherwise
        """
        settings = get_settings()
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{settings.supabase_url}/auth/v1/token?grant_type=refresh_token",
                    json={"refresh_token": refresh_token},
                    headers={
                        "apikey": settings.supabase_key,
                        "Content-Type": "application/json",
                    },
                    timeout=5.0
                )
                
                if response.status_code != 200:
                    return None
                
                return response.json()
                
        except Exception:
            return None
    
    @staticmethod
    async def revoke_token(token: str) -> bool:
        """
        Revoke a user token (logout).
        
        Args:
            token: JWT token to revoke
            
        Returns:
            True if successful, False otherwise
        """
        settings = get_settings()
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{settings.supabase_url}/auth/v1/logout",
                    headers={
                        "Authorization": f"Bearer {token}",
                        "apikey": settings.supabase_key,
                    },
                    timeout=5.0
                )
                
                return response.status_code in (200, 204)
                
        except Exception:
            return False


# Singleton instance
auth_repository = AuthRepository()

