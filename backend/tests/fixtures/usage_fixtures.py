"""Usage record-related test fixtures."""

import pytest
from unittest.mock import Mock
from datetime import datetime

from app.domain import UsageRecord
from app.domain.interfaces.usage_record_repository_interface import UsageRecordRepositoryInterface


@pytest.fixture
def mock_usage_record():
    """
    Create a mock usage record.
    
    Returns a usage record for a translation operation.
    """
    return UsageRecord(
        id="usage-123",
        user_id="user-123",
        pages_used=2,
        source_language="en",
        target_language="es",
        ocr_quality=0.95,
        translation_confidence=0.98,
        original_text_preview="Hello world, this is a test...",
        translated_text_preview="Hola mundo, esto es una prueba...",
        created_at=datetime(2024, 1, 1),
    )


@pytest.fixture
def mock_usage_record_low_quality():
    """
    Create a mock usage record with low OCR quality.
    
    Returns a usage record where OCR quality was poor.
    """
    return UsageRecord(
        id="usage-456",
        user_id="user-123",
        pages_used=1,
        source_language="en",
        target_language="es",
        ocr_quality=0.45,  # Low quality
        translation_confidence=0.87,
        original_text_preview="Blurry text that was hard to read...",
        translated_text_preview="Texto borroso que era difícil de leer...",
        created_at=datetime(2024, 1, 2),
    )


@pytest.fixture
def mock_usage_records_list():
    """
    Create a list of mock usage records.
    
    Returns multiple usage records for testing history/pagination.
    """
    return [
        UsageRecord(
            id=f"usage-{i}",
            user_id="user-123",
            pages_used=1,
            source_language="en",
            target_language="es",
            ocr_quality=0.9,
            translation_confidence=0.95,
            original_text_preview=f"Test text {i}...",
            translated_text_preview=f"Texto de prueba {i}...",
            created_at=datetime(2024, 1, i),
        )
        for i in range(1, 11)  # 10 records
    ]


@pytest.fixture
def mock_usage_record_repository():
    """
    Create a mock usage record repository.
    
    Returns a Mock object that implements UsageRecordRepositoryInterface.
    Configure return values as needed in individual tests.
    """
    return Mock(spec=UsageRecordRepositoryInterface)

