"""OCR and translation related models."""

from typing import List, Optional
from pydantic import BaseModel, Field


class LayoutBlock(BaseModel):
    """Represents a layout block in the document."""
    block_type: str = Field(..., description="Block type: title, paragraph, or list")
    content: str = Field(..., description="Text content of the block")
    translated_content: Optional[str] = Field(None, description="Translated content")


class WordMapping(BaseModel):
    """Maps an original word to its translation."""
    original: str = Field(..., description="Original word")
    translated: str = Field(..., description="Translated word")
    position: int = Field(..., description="Position in the text")


class ProcessImageRequest(BaseModel):
    """Request model for image processing (used for JSON body requests)."""
    target_language: str = Field(default="en", description="Target language ISO code")


class ProcessImageResponse(BaseModel):
    """Response model for processed image."""
    success: bool = Field(..., description="Whether processing was successful")
    original_text: str = Field(..., description="Original extracted text")
    cleaned_text: str = Field(..., description="Cleaned OCR text")
    translated_text: str = Field(..., description="Full translated text")
    source_language: str = Field(..., description="Detected source language")
    target_language: str = Field(..., description="Target translation language")
    layout_blocks: List[LayoutBlock] = Field(default_factory=list, description="Structured layout blocks")
    word_mappings: List[WordMapping] = Field(default_factory=list, description="Word-level translations")
    ocr_quality: float = Field(..., description="OCR quality score 0-1")
    translation_confidence: float = Field(..., description="Translation confidence score 0-1")
    html_output: str = Field(default="", description="Rendered HTML output")
    # New fields for quota tracking
    pages_used: int = Field(default=1, description="Number of pages consumed")
    remaining_credits: Optional[int] = Field(None, description="Remaining credits after this request")


class ErrorResponse(BaseModel):
    """Error response model."""
    success: bool = Field(default=False)
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")


class LanguageInfo(BaseModel):
    """Information about a supported language."""
    code: str = Field(..., description="ISO 639-1 language code")
    name: str = Field(..., description="Language name in English")
    native_name: str = Field(..., description="Language name in native language")


class LanguagesResponse(BaseModel):
    """Response model for available languages."""
    languages: List[LanguageInfo] = Field(..., description="List of supported languages")


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(..., description="Service status")
    tesseract_available: bool = Field(..., description="Whether Tesseract OCR is available")
    openai_configured: bool = Field(..., description="Whether OpenAI API key is configured")
    supabase_connected: bool = Field(default=False, description="Whether Supabase is connected")
    stripe_configured: bool = Field(default=False, description="Whether Stripe is configured")

