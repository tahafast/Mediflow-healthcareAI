"""LLM provider abstraction layer."""
from abc import ABC, abstractmethod
from typing import List, Dict, Any
from pydantic import BaseModel, ConfigDict
from app.core.logging import get_logger


class LLMClassificationResult(BaseModel):
    """Result from LLM classification."""

    document_type: str
    medical_specialties: List[Dict[str, Any]]  # [{"specialty": str, "confidence": float, "evidence": List[str]}]
    test_categories: List[Dict[str, Any]]  # [{"category": str, "tests": List[str], "confidence": float}]
    probable_sections: List[Dict[str, Any]]  # [{"name": str, "confidence": float}]
    summary: str
    confidence: float
    reasoning: str

    model_config = ConfigDict(extra="allow")


class BaseLLMProvider(ABC):
    """
    Abstract base class for LLM providers.

    All LLM integrations must implement this interface.
    This ensures provider-agnostic code and easy swapping.
    """

    @abstractmethod
    async def classify_document(
        self,
        cleaned_text: str,
        metadata: Dict[str, Any],
        section_hints: List[str],
    ) -> LLMClassificationResult:
        """
        Classify a document using LLM.

        Args:
            cleaned_text: Cleaned document text
            metadata: Extracted metadata
            section_hints: Hints about potential sections from Layer 1

        Returns:
            Classification result with document type, specialties, test categories, etc.
        """
        pass

    @abstractmethod
    async def extract_sections(
        self,
        cleaned_text: str,
        section_hints: List[str],
        document_type: str,
    ) -> List[Dict[str, Any]]:
        """
        Extract and identify sections from document.

        Args:
            cleaned_text: Cleaned document text
            section_hints: Hints from Layer 1
            document_type: Document type from classification

        Returns:
            List of detected sections with name, content, confidence
        """
        pass

    @abstractmethod
    async def validate_structure(self, cleaned_text: str) -> Dict[str, Any]:
        """
        Validate document structure and identify issues.

        Args:
            cleaned_text: Cleaned document text

        Returns:
            Dictionary with validation results
        """
        pass

    def get_provider_name(self) -> str:
        """Get provider name for logging."""
        return self.__class__.__name__


class OllamaProvider(BaseLLMProvider):
    """Provider for local Ollama LLM."""

    def __init__(self, base_url: str = "http://localhost:11434", model: str = "mistral"):
        """
        Initialize Ollama provider.

        Args:
            base_url: Ollama server URL
            model: Model name to use
        """
        self.base_url = base_url
        self.model = model
        self.logger = get_logger("llm.providers.ollama")

    async def classify_document(
        self,
        cleaned_text: str,
        metadata: Dict[str, Any],
        section_hints: List[str],
    ) -> LLMClassificationResult:
        """Classify document using Ollama."""
        try:
            self.logger.info(f"Classifying with Ollama ({self.model})")

            prompt = self._build_classification_prompt(cleaned_text, metadata, section_hints)

            # PLACEHOLDER: Implement actual Ollama API call
            # In production: use requests.post to /api/generate endpoint
            response = await self._call_ollama(prompt)

            result = self._parse_classification_response(response)
            return result

        except Exception as e:
            self.logger.error(f"Classification failed: {str(e)}")
            raise

    async def extract_sections(
        self,
        cleaned_text: str,
        section_hints: List[str],
        document_type: str,
    ) -> List[Dict[str, Any]]:
        """Extract sections using Ollama."""
        try:
            self.logger.info(f"Extracting sections with Ollama ({self.model})")

            prompt = self._build_section_extraction_prompt(cleaned_text, section_hints, document_type)

            response = await self._call_ollama(prompt)

            sections = self._parse_section_response(response)
            return sections

        except Exception as e:
            self.logger.error(f"Section extraction failed: {str(e)}")
            raise

    async def validate_structure(self, cleaned_text: str) -> Dict[str, Any]:
        """Validate document structure using Ollama."""
        prompt = f"""Analyze this medical document and identify any structural issues:

{cleaned_text[:1000]}

Provide a brief assessment of:
1. Overall structure quality
2. Any missing common sections
3. Potential OCR or formatting issues
4. Recommendations for improvement"""

        response = await self._call_ollama(prompt)

        return {
            "provider": "ollama",
            "validation": response,
        }

    async def _call_ollama(self, prompt: str) -> str:
        """Call Ollama API (placeholder)."""
        self.logger.debug(f"Calling Ollama with prompt length: {len(prompt)}")

        # PLACEHOLDER: Replace with actual HTTP call
        # In production:
        # import requests
        # response = requests.post(
        #     f"{self.base_url}/api/generate",
        #     json={"model": self.model, "prompt": prompt, "stream": False},
        #     timeout=120
        # )
        # return response.json()["response"]

        return "PLACEHOLDER: Ollama response for testing"

    def _build_classification_prompt(
        self, text: str, metadata: Dict[str, Any], hints: List[str]
    ) -> str:
        """Build prompt for document classification."""
        hints_str = ", ".join(hints) if hints else "None detected"

        prompt = f"""You are an expert medical document analyzer. Classify this medical document.

DOCUMENT TEXT:
{text[:2000]}

EXTRACTED METADATA:
{metadata}

SECTION HINTS FROM PREPROCESSING:
{hints_str}

Respond in JSON format with:
{{
    "document_type": "specific document type",
    "medical_specialties": [
        {{"specialty": "Hematology", "confidence": 0.95, "evidence": ["test1", "test2"]}}
    ],
    "test_categories": [
        {{"category": "Complete Blood Count", "tests": ["RBC", "WBC"], "confidence": 0.98}}
    ],
    "probable_sections": [
        {{"name": "Test Results", "confidence": 0.9}}
    ],
    "summary": "Brief summary",
    "confidence": 0.92,
    "reasoning": "Why you classified it this way"
}}"""

        return prompt

    def _build_section_extraction_prompt(
        self, text: str, hints: List[str], doc_type: str
    ) -> str:
        """Build prompt for section extraction."""
        hints_str = ", ".join(hints) if hints else "None"

        prompt = f"""Extract and identify all sections in this {doc_type}.

DOCUMENT TEXT:
{text[:2000]}

SECTION HINTS:
{hints_str}

For each section, identify:
1. Section name/title
2. Content
3. Confidence (0-1)
4. Section type (header, body, table, summary, etc.)

Respond in JSON array format."""

        return prompt

    @staticmethod
    def _parse_classification_response(response: str) -> LLMClassificationResult:
        """Parse LLM response into structured result."""
        # PLACEHOLDER: Parse JSON from response
        return LLMClassificationResult(
            document_type="Medical Report",
            medical_specialties=[
                {
                    "specialty": "General Medicine",
                    "confidence": 0.8,
                    "evidence": ["test", "results"],
                }
            ],
            test_categories=[
                {"category": "General Test", "tests": [], "confidence": 0.7}
            ],
            probable_sections=[{"name": "Results", "confidence": 0.8}],
            summary="Test document",
            confidence=0.75,
            reasoning="Placeholder response",
        )

    @staticmethod
    def _parse_section_response(response: str) -> List[Dict[str, Any]]:
        """Parse section extraction response."""
        # PLACEHOLDER: Parse JSON from response
        return [
            {
                "name": "Test Results",
                "content": "Sample content",
                "confidence": 0.85,
                "type": "body",
            }
        ]


class GeminiProvider(BaseLLMProvider):
    """Provider for Google Gemini API."""

    def __init__(self, api_key: str):
        """Initialize Gemini provider."""
        self.api_key = api_key
        self.logger = get_logger("llm.providers.gemini")

    async def classify_document(
        self,
        cleaned_text: str,
        metadata: Dict[str, Any],
        section_hints: List[str],
    ) -> LLMClassificationResult:
        """Classify document using Gemini."""
        self.logger.warning("Gemini integration not yet implemented")
        # TODO: Implement Google Gemini API integration
        raise NotImplementedError("Gemini provider not yet implemented")

    async def extract_sections(
        self,
        cleaned_text: str,
        section_hints: List[str],
        document_type: str,
    ) -> List[Dict[str, Any]]:
        """Extract sections using Gemini."""
        self.logger.warning("Gemini integration not yet implemented")
        raise NotImplementedError("Gemini provider not yet implemented")

    async def validate_structure(self, cleaned_text: str) -> Dict[str, Any]:
        """Validate document structure using Gemini."""
        self.logger.warning("Gemini integration not yet implemented")
        raise NotImplementedError("Gemini provider not yet implemented")


class OpenAIProvider(BaseLLMProvider):
    """Provider for OpenAI API."""

    def __init__(self, api_key: str, model: str = "gpt-4-turbo"):
        """Initialize OpenAI provider."""
        self.api_key = api_key
        self.model = model
        self.logger = get_logger("llm.providers.openai")

    async def classify_document(
        self,
        cleaned_text: str,
        metadata: Dict[str, Any],
        section_hints: List[str],
    ) -> LLMClassificationResult:
        """Classify document using OpenAI."""
        self.logger.warning("OpenAI integration not yet implemented")
        # TODO: Implement OpenAI API integration
        raise NotImplementedError("OpenAI provider not yet implemented")

    async def extract_sections(
        self,
        cleaned_text: str,
        section_hints: List[str],
        document_type: str,
    ) -> List[Dict[str, Any]]:
        """Extract sections using OpenAI."""
        self.logger.warning("OpenAI integration not yet implemented")
        raise NotImplementedError("OpenAI provider not yet implemented")

    async def validate_structure(self, cleaned_text: str) -> Dict[str, Any]:
        """Validate document structure using OpenAI."""
        self.logger.warning("OpenAI integration not yet implemented")
        raise NotImplementedError("OpenAI provider not yet implemented")


class ClaudeProvider(BaseLLMProvider):
    """Provider for Anthropic Claude API."""

    def __init__(self, api_key: str, model: str = "claude-opus-4-1"):
        """Initialize Claude provider."""
        self.api_key = api_key
        self.model = model
        self.logger = get_logger("llm.providers.claude")

    async def classify_document(
        self,
        cleaned_text: str,
        metadata: Dict[str, Any],
        section_hints: List[str],
    ) -> LLMClassificationResult:
        """Classify document using Claude."""
        self.logger.warning("Claude integration not yet implemented")
        # TODO: Implement Anthropic Claude API integration
        raise NotImplementedError("Claude provider not yet implemented")

    async def extract_sections(
        self,
        cleaned_text: str,
        section_hints: List[str],
        document_type: str,
    ) -> List[Dict[str, Any]]:
        """Extract sections using Claude."""
        self.logger.warning("Claude integration not yet implemented")
        raise NotImplementedError("Claude provider not yet implemented")

    async def validate_structure(self, cleaned_text: str) -> Dict[str, Any]:
        """Validate document structure using Claude."""
        self.logger.warning("Claude integration not yet implemented")
        raise NotImplementedError("Claude provider not yet implemented")
