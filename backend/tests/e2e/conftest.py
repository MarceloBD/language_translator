"""
E2E test configuration.

E2E tests are for testing complete user journeys through the actual API.
Create E2E test files here when the full application stack is ready.
"""

import pytest


@pytest.fixture(scope="session")
def api_base_url():
    """
    Base URL for the API server.
    
    Configure this when running E2E tests against a running server.
    """
    return "http://localhost:8000"


@pytest.fixture
def api_client():
    """
    HTTP client for making API requests.
    
    Example usage:
        def test_something(api_client):
            response = api_client.get("/api/endpoint")
            assert response.status_code == 200
    """
    # TODO: Implement when E2E tests are needed
    # import requests
    # return requests.Session()
    raise NotImplementedError("E2E test client not yet configured")


@pytest.fixture
def authenticated_client(api_client):
    """
    Authenticated HTTP client with valid JWT token.
    
    Example usage:
        def test_protected_endpoint(authenticated_client):
            response = authenticated_client.get("/api/protected")
            assert response.status_code == 200
    """
    # TODO: Implement authentication flow
    # 1. Create test user or login
    # 2. Get JWT token
    # 3. Add to client headers
    raise NotImplementedError("Authenticated client not yet configured")
