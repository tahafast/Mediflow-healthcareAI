"""LLM service for language model operations."""
import requests
from typing import Optional
from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger("services.llm")
settings = get_settings()


class LLMService:
    """Service for LLM operations."""

    @staticmethod
    def call_llm(prompt: str, model: Optional[str] = None) -> str:
        """Call the configured LLM."""
        logger.info(f"Calling LLM: {settings.LLM_PROVIDER}")

        if settings.LLM_PROVIDER == "ollama":
            return LLMService._call_ollama(prompt, model)
        elif settings.LLM_PROVIDER == "gemini":
            return LLMService._call_gemini(prompt)
        elif settings.LLM_PROVIDER == "openai":
            return LLMService._call_openai(prompt)
        else:
            raise ValueError(f"Unknown LLM provider: {settings.LLM_PROVIDER}")

    @staticmethod
    def _call_ollama(prompt: str, model: Optional[str] = None) -> str:
        """Call Ollama local LLM."""
        try:
            model = model or settings.OLLAMA_MODEL
            url = f"{settings.OLLAMA_BASE_URL}/api/generate"

            response = requests.post(
                url,
                json={"model": model, "prompt": prompt, "stream": False},
                timeout=60,
            )

            if response.status_code == 200:
                return response.json().get("response", "")
            else:
                logger.error(f"Ollama error: {response.status_code}")
                raise Exception("LLM request failed")

        except Exception as e:
            logger.error(f"Ollama call failed: {str(e)}")
            # Fallback to placeholder
            return LLMService._placeholder_response()

    @staticmethod
    def _call_gemini(prompt: str) -> str:
        """Call Google Gemini API."""
        # PLACEHOLDER: Integrate with Google Gemini API
        logger.warning("Gemini integration not yet implemented")
        return LLMService._placeholder_response()

    @staticmethod
    def _call_openai(prompt: str) -> str:
        """Call OpenAI API."""
        # PLACEHOLDER: Integrate with OpenAI API
        logger.warning("OpenAI integration not yet implemented")
        return LLMService._placeholder_response()

    @staticmethod
    def _placeholder_response() -> str:
        """Return placeholder LLM response."""
        return "This is a placeholder LLM response. The LLM service is not configured."
