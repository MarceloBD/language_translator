"""
Tests for credit operations - supporting the OCR/translation feature.

This tests credit-related operations that are prerequisites
for the main OCR/translation flow:
1. Estimating pages from text length
2. Checking if user has enough credits
3. Consuming credits
4. Recording usage

NOTE: OCR and translation use cases don't exist yet.
Those will be tested once the pipeline is implemented.
"""

import pytest
from unittest.mock import Mock, patch
from datetime import datetime

# Mark all tests as unit tests
pytestmark = pytest.mark.unit


class TestEstimatePages:
    """Test page estimation from text length."""
    
    def test_estimate_pages_short_text(self):
        """
        GIVEN a short text (< 2000 characters)
        WHEN estimating pages
        THEN returns 1 page minimum
        """
        from app.usecases.subscription.estimate_pages_use_case import execute
        
        # Arrange
        short_text = "Short text" * 10  # ~100 characters
        
        # Act
        pages = execute(short_text)
        
        # Assert
        assert pages == 1
        assert isinstance(pages, int)
    
    def test_estimate_pages_long_text(self):
        """
        GIVEN a long text (> 2000 characters)
        WHEN estimating pages
        THEN returns correct number of pages
        """
        from app.usecases.subscription.estimate_pages_use_case import execute
        
        # Arrange
        # Default is 2000 chars per page
        long_text = "a" * 5000  # Should be 3 pages
        
        # Act
        pages = execute(long_text)
        
        # Assert
        assert pages == 3
    
    def test_estimate_pages_exact_boundary(self):
        """
        GIVEN text exactly 2000 characters
        WHEN estimating pages
        THEN returns 1 page
        """
        from app.usecases.subscription.estimate_pages_use_case import execute
        
        # Arrange
        exact_text = "a" * 2000
        
        # Act
        pages = execute(exact_text)
        
        # Assert
        assert pages == 1
    
    def test_estimate_pages_one_over_boundary(self):
        """
        GIVEN text 2001 characters
        WHEN estimating pages
        THEN returns 2 pages
        """
        from app.usecases.subscription.estimate_pages_use_case import execute
        
        # Arrange
        over_boundary = "a" * 2001
        
        # Act
        pages = execute(over_boundary)
        
        # Assert
        assert pages == 2
    
    def test_estimate_pages_empty_text(self):
        """
        GIVEN empty text
        WHEN estimating pages
        THEN returns 1 page minimum
        """
        from app.usecases.subscription.estimate_pages_use_case import execute
        
        # Arrange
        empty_text = ""
        
        # Act
        pages = execute(empty_text)
        
        # Assert
        assert pages == 1  # Always minimum 1 page


class TestCheckUserCredits:
    """Test checking if user has enough credits."""
    
    @patch('app.usecases.subscription.check_user_credits_use_case.get_credit_balance')
    def test_check_credits_sufficient(self, mock_get_balance):
        """
        GIVEN a user with 100 available credits
        WHEN checking for 5 pages
        THEN returns True with correct balance
        """
        from app.usecases.subscription.check_user_credits_use_case import execute
        from app.models import CreditBalance
        
        # Arrange
        mock_balance = CreditBalance(
            id="bal-123",
            user_id="user-123",
            monthly_quota=100,
            monthly_used=20,
            bonus_credits=50,
            total_available=130,  # 80 + 50
            total_lifetime_pages=200,
            monthly_reset_at=datetime(2024, 2, 1),
            created_at=datetime(2024, 1, 1),
            updated_at=datetime(2024, 1, 1),
        )
        mock_get_balance.return_value = mock_balance
        
        # Act
        has_enough, balance = execute("user-123", pages_needed=5)
        
        # Assert
        assert has_enough is True
        assert balance.total_available == 130
        assert balance.user_id == "user-123"
    
    @patch('app.usecases.subscription.check_user_credits_use_case.get_credit_balance')
    def test_check_credits_insufficient(self, mock_get_balance):
        """
        GIVEN a user with 1 available credit
        WHEN checking for 5 pages
        THEN returns False
        """
        from app.usecases.subscription.check_user_credits_use_case import execute
        from app.models import CreditBalance
        
        # Arrange
        mock_balance = CreditBalance(
            id="bal-123",
            user_id="user-123",
            monthly_quota=5,
            monthly_used=4,
            bonus_credits=0,
            total_available=1,
            total_lifetime_pages=50,
            monthly_reset_at=datetime(2024, 2, 1),
            created_at=datetime(2024, 1, 1),
            updated_at=datetime(2024, 1, 1),
        )
        mock_get_balance.return_value = mock_balance
        
        # Act
        has_enough, balance = execute("user-123", pages_needed=5)
        
        # Assert
        assert has_enough is False
        assert balance.total_available == 1
    
    @patch('app.usecases.subscription.check_user_credits_use_case.get_credit_balance')
    def test_check_credits_exact_amount(self, mock_get_balance):
        """
        GIVEN a user with exactly 5 credits
        WHEN checking for 5 pages
        THEN returns True
        """
        from app.usecases.subscription.check_user_credits_use_case import execute
        from app.models import CreditBalance
        
        # Arrange
        mock_balance = CreditBalance(
            id="bal-123",
            user_id="user-123",
            monthly_quota=10,
            monthly_used=5,
            bonus_credits=0,
            total_available=5,
            total_lifetime_pages=50,
            monthly_reset_at=datetime(2024, 2, 1),
            created_at=datetime(2024, 1, 1),
            updated_at=datetime(2024, 1, 1),
        )
        mock_get_balance.return_value = mock_balance
        
        # Act
        has_enough, balance = execute("user-123", pages_needed=5)
        
        # Assert
        assert has_enough is True
    
    @patch('app.usecases.subscription.check_user_credits_use_case.get_credit_balance')
    def test_check_credits_default_one_page(self, mock_get_balance):
        """
        GIVEN a user with credits
        WHEN checking without specifying pages_needed
        THEN defaults to checking for 1 page
        """
        from app.usecases.subscription.check_user_credits_use_case import execute
        from app.models import CreditBalance
        
        # Arrange
        mock_balance = CreditBalance(
            id="bal-123",
            user_id="user-123",
            monthly_quota=10,
            monthly_used=9,
            bonus_credits=0,
            total_available=1,
            total_lifetime_pages=50,
            monthly_reset_at=datetime(2024, 2, 1),
            created_at=datetime(2024, 1, 1),
            updated_at=datetime(2024, 1, 1),
        )
        mock_get_balance.return_value = mock_balance
        
        # Act
        has_enough, balance = execute("user-123")  # No pages_needed specified
        
        # Assert
        assert has_enough is True


class TestConsumeCredits:
    """Test credit consumption."""
    
    @patch('app.usecases.subscription.consume_credits_use_case.get_credit_balance')
    @patch('app.usecases.subscription.consume_credits_use_case.credit_balances_repository')
    def test_consume_credits_success(self, mock_repo, mock_get_balance):
        """
        GIVEN a user with sufficient credits
        WHEN consuming credits
        THEN credits are deducted and returns success
        """
        from app.usecases.subscription.consume_credits_use_case import execute
        from app.models import CreditBalance
        
        # Arrange
        initial_balance = CreditBalance(
            id="bal-123",
            user_id="user-123",
            monthly_quota=100,
            monthly_used=20,
            bonus_credits=50,
            total_available=130,
            total_lifetime_pages=200,
            monthly_reset_at=datetime(2024, 2, 1),
            created_at=datetime(2024, 1, 1),
            updated_at=datetime(2024, 1, 1),
        )
        
        updated_balance = CreditBalance(
            id="bal-123",
            user_id="user-123",
            monthly_quota=100,
            monthly_used=25,  # +5 consumed
            bonus_credits=50,
            total_available=125,  # -5
            total_lifetime_pages=205,  # +5
            monthly_reset_at=datetime(2024, 2, 1),
            created_at=datetime(2024, 1, 1),
            updated_at=datetime(2024, 1, 1),
        )
        
        mock_repo.consume_credits_atomic.return_value = True
        mock_get_balance.return_value = updated_balance
        
        # Act
        success, balance = execute("user-123", pages=5)
        
        # Assert
        assert success is True
        assert balance.total_available == 125
        assert balance.monthly_used == 25
        mock_repo.consume_credits_atomic.assert_called_once_with("user-123", 5)
    
    @patch('app.usecases.subscription.consume_credits_use_case.get_credit_balance')
    @patch('app.usecases.subscription.consume_credits_use_case.credit_balances_repository')
    def test_consume_credits_insufficient(self, mock_repo, mock_get_balance):
        """
        GIVEN a user with insufficient credits
        WHEN trying to consume credits
        THEN returns failure
        """
        from app.usecases.subscription.consume_credits_use_case import execute
        from app.models import CreditBalance
        
        # Arrange
        balance = CreditBalance(
            id="bal-123",
            user_id="user-123",
            monthly_quota=5,
            monthly_used=4,
            bonus_credits=0,
            total_available=1,
            total_lifetime_pages=50,
            monthly_reset_at=datetime(2024, 2, 1),
            created_at=datetime(2024, 1, 1),
            updated_at=datetime(2024, 1, 1),
        )
        
        mock_repo.consume_credits_atomic.return_value = False
        mock_get_balance.return_value = balance
        
        # Act
        success, returned_balance = execute("user-123", pages=5)
        
        # Assert
        assert success is False
        assert returned_balance.total_available == 1  # No change
    
    @patch('app.usecases.subscription.consume_credits_use_case.get_credit_balance')
    @patch('app.usecases.subscription.consume_credits_use_case.credit_balances_repository')
    def test_consume_credits_default_one_page(self, mock_repo, mock_get_balance):
        """
        GIVEN a user with credits
        WHEN consuming without specifying pages
        THEN consumes 1 page by default
        """
        from app.usecases.subscription.consume_credits_use_case import execute
        from app.models import CreditBalance
        
        # Arrange
        balance = CreditBalance(
            id="bal-123",
            user_id="user-123",
            monthly_quota=10,
            monthly_used=5,
            bonus_credits=0,
            total_available=5,
            total_lifetime_pages=50,
            monthly_reset_at=datetime(2024, 2, 1),
            created_at=datetime(2024, 1, 1),
            updated_at=datetime(2024, 1, 1),
        )
        
        mock_repo.consume_credits_atomic.return_value = True
        mock_get_balance.return_value = balance
        
        # Act
        success, _ = execute("user-123")  # No pages specified
        
        # Assert
        assert success is True
        mock_repo.consume_credits_atomic.assert_called_once_with("user-123", 1)


class TestRecordUsage:
    """Test usage recording."""
    
    @patch('app.usecases.subscription.record_usage_use_case.usage_records_repository')
    def test_record_usage_full_data(self, mock_repo):
        """
        GIVEN complete usage data
        WHEN recording usage
        THEN all fields are saved correctly
        """
        from app.usecases.subscription.record_usage_use_case import execute
        
        # Arrange
        mock_repo.create_usage_record.return_value = None
        
        original_text = "Hello world this is a test translation"
        translated_text = "Hola mundo esta es una traducción de prueba"
        
        # Act
        success = execute(
            user_id="user-123",
            pages_used=2,
            source_language="en",
            target_language="es",
            ocr_quality=0.95,
            translation_confidence=0.98,
            original_text=original_text,
            translated_text=translated_text,
            processing_time_ms=1500
        )
        
        # Assert
        assert success is True
        mock_repo.create_usage_record.assert_called_once()
        call_kwargs = mock_repo.create_usage_record.call_args[1]
        assert call_kwargs['user_id'] == "user-123"
        assert call_kwargs['pages_used'] == 2
        assert call_kwargs['source_language'] == "en"
        assert call_kwargs['target_language'] == "es"
        assert call_kwargs['ocr_quality'] == 0.95
        assert call_kwargs['translation_confidence'] == 0.98
        assert call_kwargs['processing_time_ms'] == 1500
        # Text should be truncated to 500 chars
        assert len(call_kwargs['original_text_preview']) <= 500
        assert len(call_kwargs['translated_text_preview']) <= 500
    
    @patch('app.usecases.subscription.record_usage_use_case.usage_records_repository')
    def test_record_usage_minimal_data(self, mock_repo):
        """
        GIVEN minimal usage data (just user_id and pages)
        WHEN recording usage
        THEN records successfully with None for optional fields
        """
        from app.usecases.subscription.record_usage_use_case import execute
        
        # Arrange
        mock_repo.create_usage_record.return_value = None
        
        # Act
        success = execute(
            user_id="user-123",
            pages_used=1
        )
        
        # Assert
        assert success is True
        call_kwargs = mock_repo.create_usage_record.call_args[1]
        assert call_kwargs['user_id'] == "user-123"
        assert call_kwargs['pages_used'] == 1
        assert call_kwargs['source_language'] is None
        assert call_kwargs['target_language'] is None
        assert call_kwargs['ocr_quality'] is None
    
    @patch('app.usecases.subscription.record_usage_use_case.usage_records_repository')
    def test_record_usage_long_text_truncation(self, mock_repo):
        """
        GIVEN text longer than 500 characters
        WHEN recording usage
        THEN text is truncated to 500 chars
        """
        from app.usecases.subscription.record_usage_use_case import execute
        
        # Arrange
        mock_repo.create_usage_record.return_value = None
        long_text = "a" * 1000  # 1000 characters
        
        # Act
        success = execute(
            user_id="user-123",
            pages_used=1,
            original_text=long_text,
            translated_text=long_text
        )
        
        # Assert
        assert success is True
        call_kwargs = mock_repo.create_usage_record.call_args[1]
        assert len(call_kwargs['original_text_preview']) == 500
        assert len(call_kwargs['translated_text_preview']) == 500
    
    @patch('app.usecases.subscription.record_usage_use_case.usage_records_repository')
    def test_record_usage_repository_error_returns_false(self, mock_repo):
        """
        GIVEN repository raises an exception
        WHEN recording usage
        THEN returns False gracefully
        """
        from app.usecases.subscription.record_usage_use_case import execute
        
        # Arrange
        mock_repo.create_usage_record.side_effect = Exception("Database error")
        
        # Act
        success = execute(
            user_id="user-123",
            pages_used=1
        )
        
        # Assert
        assert success is False


class TestCreditFlowIntegration:
    """Test the complete credit flow for a typical OCR operation."""
    
    @patch('app.usecases.subscription.record_usage_use_case.usage_records_repository')
    @patch('app.usecases.subscription.consume_credits_use_case.get_credit_balance')
    @patch('app.usecases.subscription.consume_credits_use_case.credit_balances_repository')
    @patch('app.usecases.subscription.check_user_credits_use_case.get_credit_balance')
    def test_complete_credit_flow_for_translation(
        self,
        mock_check_balance,
        mock_consume_repo,
        mock_consume_get_balance,
        mock_usage_repo
    ):
        """
        GIVEN a user wants to translate text
        WHEN going through the complete credit flow
        THEN:
          1. Estimate pages from text
          2. Check if user has credits
          3. Consume credits
          4. Record usage
        """
        from app.usecases.subscription.estimate_pages_use_case import execute as estimate_pages
        from app.usecases.subscription.check_user_credits_use_case import execute as check_credits
        from app.usecases.subscription.consume_credits_use_case import execute as consume_credits
        from app.usecases.subscription.record_usage_use_case import execute as record_usage
        from app.models import CreditBalance
        
        # Arrange
        user_id = "user-123"
        extracted_text = "a" * 3000  # Should be 2 pages
        
        initial_balance = CreditBalance(
            id="bal-123",
            user_id=user_id,
            monthly_quota=100,
            monthly_used=20,
            bonus_credits=50,
            total_available=130,
            total_lifetime_pages=200,
            monthly_reset_at=datetime(2024, 2, 1),
            created_at=datetime(2024, 1, 1),
            updated_at=datetime(2024, 1, 1),
        )
        
        updated_balance = CreditBalance(
            id="bal-123",
            user_id=user_id,
            monthly_quota=100,
            monthly_used=22,  # +2
            bonus_credits=50,
            total_available=128,  # -2
            total_lifetime_pages=202,  # +2
            monthly_reset_at=datetime(2024, 2, 1),
            created_at=datetime(2024, 1, 1),
            updated_at=datetime(2024, 1, 1),
        )
        
        mock_check_balance.return_value = initial_balance
        mock_consume_repo.consume_credits_atomic.return_value = True
        mock_consume_get_balance.return_value = updated_balance
        mock_usage_repo.create_usage_record.return_value = None
        
        # Act & Assert
        
        # Step 1: Estimate pages
        pages = estimate_pages(extracted_text)
        assert pages == 2
        
        # Step 2: Check credits
        has_credits, balance = check_credits(user_id, pages_needed=pages)
        assert has_credits is True
        assert balance.total_available == 130
        
        # Step 3: Consume credits
        consumed, new_balance = consume_credits(user_id, pages=pages)
        assert consumed is True
        assert new_balance.total_available == 128
        assert new_balance.monthly_used == 22
        
        # Step 4: Record usage
        recorded = record_usage(
            user_id=user_id,
            pages_used=pages,
            source_language="en",
            target_language="es",
            ocr_quality=0.95,
            translation_confidence=0.98,
            original_text=extracted_text,
            translated_text="texto traducido...",
            processing_time_ms=2000
        )
        assert recorded is True
        
        # Verify repository calls
        mock_consume_repo.consume_credits_atomic.assert_called_once_with(user_id, 2)
        mock_usage_repo.create_usage_record.assert_called_once()

