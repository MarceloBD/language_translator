"""User-related test fixtures."""

import pytest
from unittest.mock import Mock
from datetime import datetime

from app.domain import User
from app.domain.interfaces.user_repository_interface import UserRepositoryInterface


@pytest.fixture
def mock_user():
    """
    Create a mock user entity.
    
    Returns a standard test user with:
    - ID: user-123
    - Email: test@example.com
    - Full name and avatar set
    """
    return User(
        id="user-123",
        email="test@example.com",
        full_name="Test User",
        avatar_url="https://example.com/avatar.jpg",
        created_at=datetime(2024, 1, 1),
        updated_at=datetime(2024, 1, 1),
    )


@pytest.fixture
def mock_user_premium():
    """
    Create a mock premium user entity.
    
    Returns a user with premium attributes.
    """
    return User(
        id="user-premium-456",
        email="premium@example.com",
        full_name="Premium User",
        avatar_url="https://example.com/premium-avatar.jpg",
        created_at=datetime(2024, 1, 1),
        updated_at=datetime(2024, 1, 1),
    )


@pytest.fixture
def mock_user_repository():
    """
    Create a mock user repository.
    
    Returns a Mock object that implements UserRepositoryInterface.
    Configure return values as needed in individual tests.
    """
    return Mock(spec=UserRepositoryInterface)

