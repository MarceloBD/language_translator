"""
Authentication Configuration

This module provides reusable authentication dependencies for FastAPI routes.
Using these constants ensures consistent auth behavior and makes it harder
to accidentally expose protected routes.

Usage:
    # Protected router (all routes require auth by default)
    router = APIRouter(
        prefix="/api/protected",
        dependencies=AUTH_REQUIRED
    )
    
    # Individual protected route
    @router.get("/special", dependencies=AUTH_REQUIRED)
    async def special_route():
        pass
    
    # Optional auth route
    @router.get("/maybe-auth", dependencies=AUTH_OPTIONAL)
    async def maybe_auth_route(user: OptionalUser):
        if user:
            return {"message": f"Hello {user.email}"}
        return {"message": "Hello guest"}
"""

from fastapi import Depends
from .auth import get_current_user, get_optional_user

# Authentication dependency lists
AUTH_REQUIRED = [Depends(get_current_user)]
AUTH_OPTIONAL = [Depends(get_optional_user)]

__all__ = ["AUTH_REQUIRED", "AUTH_OPTIONAL"]

