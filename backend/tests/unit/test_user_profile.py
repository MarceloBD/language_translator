"""
Tests for user profile operations.

This tests user profile management which is critical for user experience.
"""

import pytest
from unittest.mock import Mock

from app.usecases.user.dtos import UpdateUserProfileInput
from app.usecases.user import update_user_profile_use_case
from app.domain import UserNotFoundError, ProfileUpdateFailedError


class TestUserProfileUpdate:
    """Test user profile update operations."""
    
    def test_update_full_name_success(self, mock_user, mock_user_repository):
        """
        GIVEN a user with existing profile
        WHEN they update their full name
        THEN profile is updated with new name
        """
        # Arrange
        mock_user_repository.get_user_by_id.return_value = mock_user
        mock_user_repository.update_user.return_value = mock_user
        
        input_dto = UpdateUserProfileInput(
            user_id="user-123",
            full_name="Updated Name",
            avatar_url=None
        )
        
        # Act
        result = update_user_profile_use_case.execute(
            input=input_dto,
            user_repository=mock_user_repository,
        )
        
        # Assert
        assert result.is_success
        assert result.value.profile.full_name == "Updated Name"
        
        # Verify user entity was fetched and updated
        mock_user_repository.get_user_by_id.assert_called_once_with("user-123")
        mock_user_repository.update_user.assert_called_once()
    
    def test_update_avatar_url_success(self, mock_user, mock_user_repository):
        """
        GIVEN a user with existing profile
        WHEN they update their avatar
        THEN profile is updated with new avatar URL
        """
        # Arrange
        mock_user_repository.get_user_by_id.return_value = mock_user
        mock_user_repository.update_user.return_value = mock_user
        
        input_dto = UpdateUserProfileInput(
            user_id="user-123",
            full_name=None,
            avatar_url="https://example.com/new-avatar.jpg"
        )
        
        # Act
        result = update_user_profile_use_case.execute(
            input=input_dto,
            user_repository=mock_user_repository,
        )
        
        # Assert
        assert result.is_success
        assert result.value.profile.avatar_url == "https://example.com/new-avatar.jpg"
    
    def test_update_both_fields_success(self, mock_user, mock_user_repository):
        """
        GIVEN a user with existing profile
        WHEN they update both name and avatar
        THEN both fields are updated
        """
        # Arrange
        mock_user_repository.get_user_by_id.return_value = mock_user
        mock_user_repository.update_user.return_value = mock_user
        
        input_dto = UpdateUserProfileInput(
            user_id="user-123",
            full_name="New Name",
            avatar_url="https://example.com/new-avatar.jpg"
        )
        
        # Act
        result = update_user_profile_use_case.execute(
            input=input_dto,
            user_repository=mock_user_repository,
        )
        
        # Assert
        assert result.is_success
        assert result.value.profile.full_name == "New Name"
        assert result.value.profile.avatar_url == "https://example.com/new-avatar.jpg"
    
    def test_update_nonexistent_user_fails(self, mock_user_repository):
        """
        GIVEN a user ID that doesn't exist
        WHEN profile update is attempted
        THEN operation fails with not found error
        """
        # Arrange
        mock_user_repository.get_user_by_id.return_value = None
        
        input_dto = UpdateUserProfileInput(
            user_id="nonexistent-user",
            full_name="New Name"
        )
        
        # Act
        result = update_user_profile_use_case.execute(
            input=input_dto,
            user_repository=mock_user_repository,
        )
        
        # Assert
        assert result.is_failure
        assert isinstance(result.error, UserNotFoundError)
        
        # Verify no update was attempted
        mock_user_repository.update_user.assert_not_called()
    
    def test_update_with_persistence_failure(self, mock_user, mock_user_repository):
        """
        GIVEN a user with existing profile
        WHEN update fails to persist
        THEN operation fails with appropriate error
        """
        # Arrange
        mock_user_repository.get_user_by_id.return_value = mock_user
        mock_user_repository.update_user.return_value = None  # Persistence failed
        
        input_dto = UpdateUserProfileInput(
            user_id="user-123",
            full_name="New Name"
        )
        
        # Act
        result = update_user_profile_use_case.execute(
            input=input_dto,
            user_repository=mock_user_repository,
        )
        
        # Assert
        assert result.is_failure
        assert isinstance(result.error, ProfileUpdateFailedError)

