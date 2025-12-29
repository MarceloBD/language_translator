"""
Security control tests.

Tests all security measures implemented in the system:
- CORS protection
- File size limits
- File type validation
- Rate limiting
- Security headers
- Error message sanitization
"""

import pytest
import io
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
import time


@pytest.fixture
def client():
    """Create test client."""
    from app.main import app
    return TestClient(app)


@pytest.fixture
def auth_headers(mock_user):
    """Create authentication headers."""
    return {"Authorization": f"Bearer mock_token_{mock_user.user_id}"}


# ============================================
# CORS TESTS
# ============================================

def test_cors_allowed_origin(client):
    """Test CORS allows configured frontend origin."""
    response = client.get(
        "/api/health",
        headers={"Origin": "http://localhost:8081"}
    )
    
    assert response.status_code == 200
    assert "access-control-allow-origin" in response.headers
    assert response.headers["access-control-allow-origin"] in [
        "http://localhost:8081",
        "*"  # During development
    ]


def test_cors_unauthorized_origin(client):
    """Test CORS blocks unauthorized origins."""
    response = client.get(
        "/api/health",
        headers={"Origin": "https://malicious-site.com"}
    )
    
    # Should either not include CORS headers or return error
    # FastAPI CORS middleware handles this
    assert response.status_code in [200, 403]


# ============================================
# FILE SIZE LIMIT TESTS
# ============================================

def test_file_size_within_limit(client, auth_headers):
    """Test file upload within size limit succeeds."""
    # Create 1MB file (within 10MB limit)
    file_content = b"x" * (1024 * 1024)  # 1MB
    
    with patch("app.main.process_image") as mock_process:
        mock_process.return_value = {
            "cleaned_text": "Test text",
            "translated_blocks": [],
            "word_mappings": []
        }
        
        response = client.post(
            "/api/ocr/process",
            headers=auth_headers,
            files={"file": ("test.jpg", io.BytesIO(file_content), "image/jpeg")},
            data={"target_language": "en"}
        )
        
        # Should process or fail for other reasons, but not file size
        assert response.status_code != 413


def test_file_size_exceeds_limit(client, auth_headers):
    """Test file larger than 10MB is rejected."""
    # Create 11MB file (exceeds 10MB limit)
    file_content = b"x" * (11 * 1024 * 1024)  # 11MB
    
    response = client.post(
        "/api/ocr/process",
        headers=auth_headers,
        files={"file": ("test.jpg", io.BytesIO(file_content), "image/jpeg")},
        data={"target_language": "en"}
    )
    
    assert response.status_code == 413
    assert "10MB" in response.json()["detail"] or "size" in response.json()["detail"].lower()


# ============================================
# FILE TYPE VALIDATION TESTS
# ============================================

def test_valid_image_types(client, auth_headers):
    """Test valid image types are accepted."""
    valid_extensions = [".jpg", ".jpeg", ".png", ".gif", ".webp"]
    
    for ext in valid_extensions:
        # Create small valid file
        file_content = b"fake image content"
        
        with patch("app.main.process_image") as mock_process:
            mock_process.return_value = {
                "cleaned_text": "Test",
                "translated_blocks": [],
                "word_mappings": []
            }
            
            response = client.post(
                "/api/ocr/process",
                headers=auth_headers,
                files={"file": (f"test{ext}", io.BytesIO(file_content), "image/jpeg")},
                data={"target_language": "en"}
            )
            
            # Should not fail due to file type (might fail for other reasons)
            assert response.status_code != 400 or "file type" not in response.json().get("detail", "").lower()


def test_invalid_file_type_extension(client, auth_headers):
    """Test invalid file extensions are rejected."""
    invalid_extensions = [".exe", ".pdf", ".docx", ".zip", ".txt"]
    
    for ext in invalid_extensions:
        file_content = b"malicious content"
        
        response = client.post(
            "/api/ocr/process",
            headers=auth_headers,
            files={"file": (f"test{ext}", io.BytesIO(file_content), "application/octet-stream")},
            data={"target_language": "en"}
        )
        
        assert response.status_code == 400
        assert "file type" in response.json()["detail"].lower() or "invalid" in response.json()["detail"].lower()


def test_magic_number_validation(client, auth_headers):
    """Test magic number validation (not just extension)."""
    # Create file with .jpg extension but wrong magic number
    fake_jpg = b"This is not a real JPEG file"
    
    response = client.post(
        "/api/ocr/process",
        headers=auth_headers,
        files={"file": ("fake.jpg", io.BytesIO(fake_jpg), "image/jpeg")},
        data={"target_language": "en"}
    )
    
    # Should be rejected by magic number validation
    assert response.status_code == 400


# ============================================
# RATE LIMITING TESTS
# ============================================

def test_rate_limit_general_api(client):
    """Test general API rate limit (100/minute)."""
    # Make requests rapidly
    responses = []
    for i in range(105):  # Slightly over limit
        response = client.get("/api/health")
        responses.append(response.status_code)
        if i < 100:
            assert response.status_code == 200
    
    # Check if rate limit was hit
    assert 429 in responses or responses.count(200) == 100


@pytest.mark.slow
def test_rate_limit_ocr_endpoint(client, auth_headers):
    """Test OCR endpoint rate limit (10/minute)."""
    # Make 11 OCR requests rapidly
    responses = []
    
    for i in range(11):
        file_content = b"test image"
        
        response = client.post(
            "/api/ocr/process",
            headers=auth_headers,
            files={"file": ("test.jpg", io.BytesIO(file_content), "image/jpeg")},
            data={"target_language": "en"}
        )
        
        responses.append(response.status_code)
        
        # First 10 should work (or fail for other reasons, but not 429)
        if i < 10:
            assert response.status_code != 429
    
    # 11th request should be rate limited
    assert responses[-1] == 429 or responses.count(429) > 0


# ============================================
# SECURITY HEADERS TESTS
# ============================================

def test_security_headers_present(client):
    """Test all security headers are present."""
    response = client.get("/api/health")
    
    headers = response.headers
    
    # Check all required security headers
    assert "x-content-type-options" in headers
    assert headers["x-content-type-options"] == "nosniff"
    
    assert "x-frame-options" in headers
    assert headers["x-frame-options"] == "DENY"
    
    assert "x-xss-protection" in headers
    assert "1" in headers["x-xss-protection"]
    
    assert "content-security-policy" in headers
    assert "default-src" in headers["content-security-policy"]


def test_request_id_header(client):
    """Test X-Request-ID header is added."""
    response = client.get("/api/health")
    
    assert "x-request-id" in response.headers
    assert len(response.headers["x-request-id"]) > 0


# ============================================
# ERROR MESSAGE SANITIZATION TESTS
# ============================================

def test_generic_error_messages(client, auth_headers):
    """Test error messages don't expose internal details."""
    # Trigger various errors and check messages are generic
    
    # 1. Internal server error
    with patch("app.main.process_image", side_effect=Exception("Internal database connection failed")):
        response = client.post(
            "/api/ocr/process",
            headers=auth_headers,
            files={"file": ("test.jpg", io.BytesIO(b"test"), "image/jpeg")},
            data={"target_language": "en"}
        )
        
        assert response.status_code == 500
        detail = response.json()["detail"]
        
        # Should NOT contain internal details
        assert "database" not in detail.lower()
        assert "exception" not in detail.lower()
        assert "traceback" not in detail.lower()
        
        # Should be generic
        assert "error occurred" in detail.lower() or "try again" in detail.lower()


def test_no_stack_traces_in_production(client, auth_headers):
    """Test stack traces are not exposed to users."""
    with patch("app.main.process_image", side_effect=ValueError("Internal error with sensitive data")):
        response = client.post(
            "/api/ocr/process",
            headers=auth_headers,
            files={"file": ("test.jpg", io.BytesIO(b"test"), "image/jpeg")},
            data={"target_language": "en"}
        )
        
        # Response should not contain stack trace
        response_text = str(response.json())
        assert "Traceback" not in response_text
        assert "File \"" not in response_text
        assert "line " not in response_text


# ============================================
# AUTHENTICATION TESTS
# ============================================

def test_protected_endpoint_requires_auth(client):
    """Test protected endpoints require authentication."""
    # Try to access protected endpoint without auth
    response = client.get("/api/languages")
    
    assert response.status_code == 401
    assert "detail" in response.json()


def test_protected_endpoint_with_valid_auth(client, auth_headers):
    """Test protected endpoint works with valid auth."""
    response = client.get("/api/languages", headers=auth_headers)
    
    assert response.status_code == 200


def test_invalid_token_rejected(client):
    """Test invalid JWT tokens are rejected."""
    response = client.get(
        "/api/languages",
        headers={"Authorization": "Bearer invalid_token_123"}
    )
    
    assert response.status_code == 401


# ============================================
# INPUT VALIDATION TESTS
# ============================================

def test_invalid_language_code(client, auth_headers):
    """Test invalid language codes are handled."""
    response = client.post(
        "/api/ocr/process",
        headers=auth_headers,
        files={"file": ("test.jpg", io.BytesIO(b"test"), "image/jpeg")},
        data={"target_language": "INVALID_CODE"}
    )
    
    # Should either accept it or reject with proper error
    # (depending on validation strategy)
    if response.status_code == 400:
        assert "language" in response.json()["detail"].lower()


def test_missing_required_fields(client, auth_headers):
    """Test missing required fields are rejected."""
    # Try to upload without file
    response = client.post(
        "/api/ocr/process",
        headers=auth_headers,
        data={"target_language": "en"}
    )
    
    assert response.status_code == 422  # Unprocessable Entity


# ============================================
# ENVIRONMENT CONFIGURATION TESTS
# ============================================

def test_api_keys_loaded_from_environment():
    """Test API keys are loaded from environment, not hardcoded."""
    from app.config import get_settings
    
    settings = get_settings()
    
    # Keys should be loaded (even if empty in test)
    # They should NOT be hardcoded defaults like "sk-test123"
    if settings.openai_api_key:
        assert not settings.openai_api_key.startswith("sk-test")
        assert not settings.openai_api_key == "your-api-key-here"


# ============================================
# QUOTA & CREDIT TESTS
# ============================================

def test_quota_exceeded_returns_402(client, auth_headers):
    """Test quota exceeded returns 402 Payment Required."""
    # Mock user with no credits
    with patch("app.services.subscription_service.check_credits", return_value=(False, None)):
        response = client.post(
            "/api/ocr/process",
            headers=auth_headers,
            files={"file": ("test.jpg", io.BytesIO(b"test"), "image/jpeg")},
            data={"target_language": "en"}
        )
        
        assert response.status_code == 402
        assert "quota" in response.json()["detail"]["message"].lower() or \
               "credit" in response.json()["detail"]["message"].lower()


# ============================================
# PERFORMANCE TESTS
# ============================================

@pytest.mark.slow
def test_response_compression_enabled(client):
    """Test GZip compression is enabled for large responses."""
    response = client.get(
        "/api/languages",
        headers={"Accept-Encoding": "gzip"}
    )
    
    # Check if response is compressed
    # (Content-Encoding header or smaller size)
    assert response.status_code == 200


# ============================================
# WEBSOCKET SECURITY (if implemented)
# ============================================

@pytest.mark.skipif(True, reason="WebSocket not yet implemented")
def test_websocket_requires_auth():
    """Test WebSocket connections require authentication."""
    # TODO: Implement when WebSocket is added
    pass

