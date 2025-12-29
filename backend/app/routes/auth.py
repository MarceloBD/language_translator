"""
Authentication routes - Pure presentation layer.
"""

from fastapi import APIRouter, Depends, HTTPException

from ..auth import CurrentUser, FullUser
from ..auth_config import AUTH_REQUIRED
from ..models import UserProfile, UserStats, UpdateProfileRequest
from ..dependencies import (
    GetCurrentUserProfileUseCase,
    GetUserStatsUseCase,
    UpdateUserProfileUseCase,
    DeleteUserAccountUseCase,
)

# All routes in this router require authentication by default
router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"],
    dependencies=AUTH_REQUIRED
)


@router.get("/me", response_model=UserProfile)
async def get_current_user_profile(
    user: FullUser,
    get_profile_uc: GetCurrentUserProfileUseCase,
):
    """
    Get the current authenticated user's profile.
    
    Pure presentation layer - model building in use case.
    """
    return get_profile_uc(
        user_id=user.user_id,
        email=user.email,
        full_name=user.full_name,
        avatar_url=user.avatar_url
    )


@router.get("/stats", response_model=UserStats)
async def get_current_user_stats(
    user: CurrentUser,
    get_stats_uc: GetUserStatsUseCase,
):
    """
    Get the current user's usage statistics.
    
    Pure presentation layer.
    """
    return get_stats_uc(user.user_id)


@router.patch("/profile", response_model=UserProfile)
async def update_profile(
    request: UpdateProfileRequest,
    user: CurrentUser,
    update_profile_uc: UpdateUserProfileUseCase,
):
    """
    Update the current user's profile.
    
    Pure presentation layer - only HTTP error handling.
    """
    result = update_profile_uc(
        user.user_id,
        full_name=request.full_name,
        avatar_url=request.avatar_url
    )
    
    if not result:
        raise HTTPException(status_code=500, detail="Failed to update profile")
    
    return result


@router.delete("/account")
async def delete_account(
    user: CurrentUser,
    delete_account_uc: DeleteUserAccountUseCase,
):
    """
    Delete the current user's account.
    This is permanent and cannot be undone.
    
    Pure presentation layer - only HTTP handling and response formatting.
    """
    success = delete_account_uc(user.user_id)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to delete account")
    
    # Response formatting - presentation concern
    return {"message": "Account deleted successfully"}

