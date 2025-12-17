"""
Authentication routes.
"""

from fastapi import APIRouter, Depends, HTTPException

from ..auth import CurrentUser, FullUser
from ..models import UserProfile, UserStats, UpdateProfileRequest
from ..services import user_service

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.get("/me", response_model=UserProfile)
async def get_current_user_profile(user: FullUser):
    """
    Get the current authenticated user's profile.
    """
    return UserProfile(
        user_id=user.user_id,
        email=user.email,
        full_name=user.full_name,
        avatar_url=user.avatar_url
    )


@router.get("/stats", response_model=UserStats)
async def get_current_user_stats(user: CurrentUser):
    """
    Get the current user's usage statistics.
    """
    return user_service.get_user_stats(user.user_id)


@router.patch("/profile", response_model=UserProfile)
async def update_profile(
    request: UpdateProfileRequest,
    user: CurrentUser
):
    """
    Update the current user's profile.
    """
    result = user_service.update_user_profile(
        user.user_id,
        full_name=request.full_name,
        avatar_url=request.avatar_url
    )
    
    if not result:
        raise HTTPException(status_code=500, detail="Failed to update profile")
    
    return result


@router.delete("/account")
async def delete_account(user: CurrentUser):
    """
    Delete the current user's account.
    This is permanent and cannot be undone.
    """
    success = user_service.delete_user_account(user.user_id)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to delete account")
    
    return {"message": "Account deleted successfully"}

