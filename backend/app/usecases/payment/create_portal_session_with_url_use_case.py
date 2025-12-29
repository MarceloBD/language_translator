"""
Create customer portal session with URL building use case.

This use case encapsulates URL building for portal sessions.
"""

from dataclasses import dataclass
from ...config import get_settings


@dataclass
class CreatePortalInput:
    """Input for creating a portal session."""
    user_id: str


@dataclass
class CreatePortalOutput:
    """Output from creating a portal session."""
    portal_url: str


def execute(input: CreatePortalInput) -> CreatePortalOutput:
    """
    Create a customer portal session with proper URL building.
    
    Args:
        input: CreatePortalInput with user ID
        
    Returns:
        CreatePortalOutput with portal URL
        
    Raises:
        ValueError: If user has no Stripe customer record
    """
    # Import here to avoid circular dependency
    from . import create_customer_portal_session_use_case
    
    # Get configuration
    settings = get_settings()
    
    # Build return URL from configuration
    return_url = f"{settings.frontend_url}/account"
    
    # Delegate to actual portal use case
    result = create_customer_portal_session_use_case.execute(
        user_id=input.user_id,
        return_url=return_url
    )
    
    return CreatePortalOutput(
        portal_url=result["portal_url"]
    )

