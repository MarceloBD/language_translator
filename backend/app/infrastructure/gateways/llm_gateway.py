"""OpenAI LLM Gateway Implementation."""

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

from ..interfaces.llm_gateway import (
    LLMGatewayInterface,
    LLMMessage,
    LLMVisionMessage,
    LLMResponse,
)


class OpenAIGateway:
    """OpenAI implementation of LLM Gateway."""
    
    def __init__(self, api_key: str, model: str = "gpt-4o-mini", temperature: float = 0):
        """
        Initialize OpenAI gateway.
        
        Args:
            api_key: OpenAI API key
            model: Model to use
            temperature: Sampling temperature
        """
        self.model = model
        self.llm = ChatOpenAI(
            model=model,
            temperature=temperature,
            api_key=api_key
        )
    
    def invoke_text(self, prompt: str) -> LLMResponse:
        """
        Invoke LLM with text prompt.
        
        Args:
            prompt: Text prompt
            
        Returns:
            LLM response
        """
        response = self.llm.invoke(prompt)
        
        return LLMResponse(
            content=response.content,
            model=self.model,
            usage=response.response_metadata.get("token_usage") if hasattr(response, "response_metadata") else None
        )
    
    def invoke_vision(self, message: LLMVisionMessage) -> LLMResponse:
        """
        Invoke LLM with vision capabilities.
        
        Args:
            message: Vision message with text and image
            
        Returns:
            LLM response
        """
        human_message = HumanMessage(
            content=[
                {
                    "type": "text",
                    "text": message.text
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:{message.media_type};base64,{message.image_data}"
                    }
                }
            ]
        )
        
        response = self.llm.invoke([human_message])
        
        return LLMResponse(
            content=response.content,
            model=self.model,
            usage=response.response_metadata.get("token_usage") if hasattr(response, "response_metadata") else None
        )


