"""Factory for creating LLM providers."""
from typing import Optional
from app.core.config import get_settings
from app.core.logging import get_logger
from app.agents.document.llm.base import (
    BaseLLMProvider,
    OllamaProvider,
    GeminiProvider,
    OpenAIProvider,
    ClaudeProvider,
)

logger = get_logger("llm.factory")


class LLMProviderFactory:
    """Factory for creating configured LLM providers."""

    _providers = {
        'ollama': OllamaProvider,
        'gemini': GeminiProvider,
        'openai': OpenAIProvider,
        'claude': ClaudeProvider,
    }

    @staticmethod
    def create_provider(provider_name: Optional[str] = None) -> BaseLLMProvider:
        """
        Create LLM provider based on configuration.

        Args:
            provider_name: Override provider name (if None, uses settings)

        Returns:
            Configured LLM provider instance

        Raises:
            ValueError: If provider not supported or not configured
        """
        settings = get_settings()

        # Use provided name or fall back to settings
        name = provider_name or settings.LLM_PROVIDER

        logger.info(f"Creating LLM provider: {name}")

        if name not in LLMProviderFactory._providers:
            raise ValueError(f"Unknown LLM provider: {name}. Supported: {list(LLMProviderFactory._providers.keys())}")

        provider_class = LLMProviderFactory._providers[name]

        # Initialize provider with configuration
        if name == 'ollama':
            provider = OllamaProvider(
                base_url=settings.OLLAMA_BASE_URL,
                model=settings.OLLAMA_MODEL,
            )

        elif name == 'gemini':
            if not settings.GEMINI_API_KEY:
                raise ValueError("GEMINI_API_KEY not configured")
            provider = GeminiProvider(api_key=settings.GEMINI_API_KEY)

        elif name == 'openai':
            if not settings.OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY not configured")
            provider = OpenAIProvider(api_key=settings.OPENAI_API_KEY)

        elif name == 'claude':
            if not settings.OPENAI_API_KEY:  # Assuming Anthropic key in this field
                raise ValueError("Anthropic API key not configured")
            provider = ClaudeProvider(api_key=settings.OPENAI_API_KEY)

        logger.info(f"LLM provider created: {provider.get_provider_name()}")
        return provider

    @staticmethod
    def register_provider(name: str, provider_class: type) -> None:
        """
        Register a new provider (for custom extensions).

        Args:
            name: Provider identifier
            provider_class: Class implementing BaseLLMProvider
        """
        if not issubclass(provider_class, BaseLLMProvider):
            raise TypeError(f"{provider_class} must inherit from BaseLLMProvider")

        LLMProviderFactory._providers[name] = provider_class
        logger.info(f"Registered new LLM provider: {name}")

    @staticmethod
    def get_available_providers() -> list:
        """Get list of available provider names."""
        return list(LLMProviderFactory._providers.keys())
