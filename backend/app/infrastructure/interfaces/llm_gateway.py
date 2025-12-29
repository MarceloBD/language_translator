"""LLM Gateway Interface - Abstraction for Large Language Model operations."""

from typing import Protocol, List
from dataclasses import dataclass


@dataclass
class LLMMessage:
    """Message for LLM communication."""
    role: str  # "system", "user", "assistant"
    content: str


@dataclass
class LLMVisionMessage:
    """Message with image for vision LLM."""
    text: str
    image_data: str  # base64 encoded
    media_type: str  # "image/jpeg", "image/png", etc.


@dataclass
class LLMResponse:
    """Response from LLM."""
    content: str
    model: str
    usage: dict | None = None


class LLMGatewayInterface(Protocol):
    """Interface for LLM operations."""
    
    def invoke_text(self, prompt: str) -> LLMResponse:
        """
        Invoke LLM with text prompt.
        
        Args:
            prompt: Text prompt
            
        Returns:
            LLM response
        """
        ...
    
    def invoke_vision(self, message: LLMVisionMessage) -> LLMResponse:
        """
        Invoke LLM with vision capabilities.
        
        Args:
            message: Vision message with text and image
            
        Returns:
            LLM response
        """
        ...


