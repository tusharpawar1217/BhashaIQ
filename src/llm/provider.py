"""LLM provider abstraction for multi-provider support."""

from abc import ABC, abstractmethod
from functools import lru_cache
from typing import Any, Dict, Optional

from src.core.config import get_settings
from src.core.logging import get_logger

logger = get_logger(__name__)


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""

    @abstractmethod
    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Generate completion from LLM.
        
        Args:
            system_prompt: System message
            user_prompt: User message
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            
        Returns:
            Dict with 'content', 'input_tokens', 'output_tokens'
        """
        pass


class OpenAIProvider(LLMProvider):
    """OpenAI GPT provider."""

    def __init__(self):
        """Initialize OpenAI client."""
        settings = get_settings()
        
        from openai import OpenAI
        
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = "gpt-4o-mini"  # Cost-effective, multilingual
        
        logger.info("openai_provider_initialized", model=self.model)

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Generate completion from OpenAI."""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=temperature,
                max_tokens=max_tokens or 1024,
            )
            
            content = response.choices[0].message.content
            input_tokens = response.usage.prompt_tokens
            output_tokens = response.usage.completion_tokens
            
            return {
                "content": content,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
            }
            
        except Exception as e:
            logger.error("openai_generation_failed", error=str(e))
            raise


@lru_cache(maxsize=1)
def get_llm_provider() -> LLMProvider:
    """Get LLM provider instance (cached).
    
    Returns:
        LLM provider instance
    """
    # For now, only OpenAI supported
    # Future: Add Anthropic, Gemini, local models
    return OpenAIProvider()
