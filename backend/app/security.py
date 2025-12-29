"""Security utilities and middleware."""

import logging
import hashlib
import secrets
from typing import Optional
from functools import wraps
from fastapi import HTTPException, Request
from datetime import datetime, timedelta

# Configure secure logging
logger = logging.getLogger(__name__)


class SecurityConfig:
    """Security configuration constants."""
    
    # File upload limits
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
    ALLOWED_IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}
    ALLOWED_CONTENT_TYPES = {'image/jpeg', 'image/png', 'image/gif', 'image/webp'}
    
    # Rate limiting (requests per minute)
    RATE_LIMIT_OCR = 10  # Max 10 OCR requests per minute
    RATE_LIMIT_AUTH = 5  # Max 5 login attempts per minute
    RATE_LIMIT_API = 60  # Max 60 general API calls per minute
    
    # Session security
    SESSION_TIMEOUT_MINUTES = 60
    TOKEN_REFRESH_THRESHOLD_MINUTES = 10


class SensitiveDataFilter(logging.Filter):
    """Filter to redact sensitive data from logs."""
    
    SENSITIVE_PATTERNS = {
        'password', 'token', 'api_key', 'secret', 'key',
        'credit_card', 'ssn', 'social_security'
    }
    
    def filter(self, record: logging.LogRecord) -> bool:
        """Filter log records to redact sensitive data."""
        if hasattr(record, 'msg'):
            msg_lower = str(record.msg).lower()
            for pattern in self.SENSITIVE_PATTERNS:
                if pattern in msg_lower:
                    # Replace sensitive values with redacted placeholder
                    record.msg = self._redact_sensitive_data(str(record.msg))
                    break
        return True
    
    @staticmethod
    def _redact_sensitive_data(message: str) -> str:
        """Redact sensitive information from message."""
        # Simple redaction - in production, use more sophisticated pattern matching
        sensitive_terms = ['password=', 'token=', 'api_key=', 'secret=']
        for term in sensitive_terms:
            if term in message.lower():
                # Redact everything after the sensitive term until whitespace
                parts = message.split(term)
                if len(parts) > 1:
                    redacted = parts[0] + term + "***REDACTED***"
                    remaining = parts[1].split()[1:] if ' ' in parts[1] else []
                    if remaining:
                        redacted += " " + " ".join(remaining)
                    message = redacted
        return message


def hash_user_id_for_logging(user_id: str) -> str:
    """
    Create a hash of user ID for logging purposes.
    
    This allows tracking user actions in logs without exposing actual user IDs.
    
    Args:
        user_id: The actual user ID
        
    Returns:
        Hashed representation suitable for logging
    """
    # Use first 8 characters of SHA256 hash
    hash_obj = hashlib.sha256(user_id.encode())
    return hash_obj.hexdigest()[:8]


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename to prevent path traversal attacks.
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename safe for use
    """
    # Remove path components
    import os
    filename = os.path.basename(filename)
    
    # Remove potentially dangerous characters
    dangerous_chars = ['..', '/', '\\', '<', '>', ':', '"', '|', '?', '*', '\x00']
    for char in dangerous_chars:
        filename = filename.replace(char, '_')
    
    # Limit length
    if len(filename) > 255:
        ext = filename.split('.')[-1] if '.' in filename else ''
        filename = filename[:250] + ('.' + ext if ext else '')
    
    return filename or "unknown"


def generate_secure_token(length: int = 32) -> str:
    """
    Generate a cryptographically secure random token.
    
    Args:
        length: Length of token in bytes (will be hex encoded, so actual length is 2x)
        
    Returns:
        Hex-encoded secure random token
    """
    return secrets.token_hex(length)


def validate_file_upload(
    content: bytes,
    filename: str,
    content_type: Optional[str]
) -> tuple[bool, Optional[str]]:
    """
    Validate uploaded file for security.
    
    Args:
        content: File content bytes
        filename: Original filename
        content_type: Content-Type header
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check file size
    if len(content) > SecurityConfig.MAX_FILE_SIZE:
        return False, f"File too large. Maximum size is {SecurityConfig.MAX_FILE_SIZE / 1024 / 1024}MB"
    
    # Check file extension
    import os
    ext = os.path.splitext(filename)[1].lower()
    if ext not in SecurityConfig.ALLOWED_IMAGE_EXTENSIONS:
        return False, f"Invalid file type. Allowed: {', '.join(SecurityConfig.ALLOWED_IMAGE_EXTENSIONS)}"
    
    # Check content type
    if content_type and content_type not in SecurityConfig.ALLOWED_CONTENT_TYPES:
        return False, "Invalid content type"
    
    # Basic magic number check (file signature)
    if not _is_valid_image(content):
        return False, "File does not appear to be a valid image"
    
    return True, None


def _is_valid_image(content: bytes) -> bool:
    """Check if content starts with valid image file signature."""
    if len(content) < 12:
        return False
    
    # Check for common image file signatures (magic numbers)
    signatures = {
        b'\xFF\xD8\xFF': 'jpeg',  # JPEG
        b'\x89PNG\r\n\x1a\n': 'png',  # PNG
        b'GIF87a': 'gif',  # GIF87a
        b'GIF89a': 'gif',  # GIF89a
        b'RIFF': 'webp',  # WebP (partial check)
    }
    
    for signature in signatures:
        if content.startswith(signature):
            return True
    
    return False


# Configure logging with sensitive data filter
def setup_secure_logging():
    """Configure logging with security filters."""
    # Add filter to root logger
    logger = logging.getLogger()
    logger.addFilter(SensitiveDataFilter())
    
    # Configure format
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )


def log_security_event(event_type: str, details: dict, level: str = "WARNING"):
    """
    Log security-related events.
    
    Args:
        event_type: Type of security event
        details: Event details (will be sanitized)
        level: Log level (INFO, WARNING, ERROR, CRITICAL)
    """
    # Sanitize details
    sanitized_details = {k: v for k, v in details.items() if k not in ['password', 'token', 'secret']}
    
    log_message = f"Security Event: {event_type} - {sanitized_details}"
    
    if level == "CRITICAL":
        logger.critical(log_message)
    elif level == "ERROR":
        logger.error(log_message)
    elif level == "WARNING":
        logger.warning(log_message)
    else:
        logger.info(log_message)

