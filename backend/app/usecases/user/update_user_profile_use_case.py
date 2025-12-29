"""Update user profile use case - Clean Architecture with full DI."""

from ...domain import UserNotFoundError, ProfileUpdateFailedError
from ...domain.interfaces.user_repository_interface import UserRepositoryInterface
from ..common import Result, Success, Failure
from .dtos import UpdateUserProfileInput, UpdateUserProfileOutput, UserProfileData


def execute(
    input: UpdateUserProfileInput,
    user_repository: UserRepositoryInterface,
) -> Result[UpdateUserProfileOutput, UserNotFoundError]:
    """
    Update user's profile information.
    
    Args:
        input: Input DTO with user ID and optional fields to update
        user_repository: User repository (injected)
        
    Returns:
        Result with updated profile data, or error
    """
    try:
        # Get user entity
        user = user_repository.get_user_by_id(input.user_id)
        if not user:
            return Failure(UserNotFoundError(input.user_id))
        
        # Update profile in domain entity (with validation)
        user.update_profile(
            full_name=input.full_name,
            avatar_url=input.avatar_url
        )
        
        # Persist updated entity
        updated_user = user_repository.update_user(user)
        if not updated_user:
            return Failure(ProfileUpdateFailedError(input.user_id, "Failed to persist changes"))
        
        return Success(UpdateUserProfileOutput(
            profile=UserProfileData(
                user_id=updated_user.id,
                email=updated_user.email,
                full_name=updated_user.full_name,
                avatar_url=updated_user.avatar_url,
                created_at=updated_user.created_at,
                updated_at=updated_user.updated_at,
            )
        ))
        
    except ValueError as e:
        return Failure(ProfileUpdateFailedError(input.user_id, str(e)))
    except Exception as e:
        return Failure(UserNotFoundError(input.user_id))
