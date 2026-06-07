"""Explanation generation agent."""
from typing import Any, Dict
from app.core.logging import get_logger
from app.services.llm_service import LLMService

logger = get_logger("agents.explanation")


class ExplanationAgent:
    """Agent for generating plain-language explanations."""

    @staticmethod
    async def generate_explanation(
        entities: Dict[str, Any], abnormalities: list
    ) -> str:
        """Generate plain-language explanation of findings."""
        logger.info("Generating explanation")

        # PLACEHOLDER: Use LLM to generate patient-friendly explanation
        prompt = f"""
        Based on the following medical entities and abnormalities,
        generate a clear, patient-friendly explanation (3-5 sentences):

        Entities: {entities}
        Abnormalities: {abnormalities}

        Do not provide medical advice. Do not make diagnoses.
        """

        explanation = await ExplanationAgent._call_llm(prompt)

        return explanation

    @staticmethod
    async def _call_llm(prompt: str) -> str:
        """Call LLM for explanation generation."""
        try:
            response = LLMService.call_llm(prompt)
            return response
        except Exception as e:
            logger.error(f"LLM call failed: {str(e)}")
            return "Unable to generate explanation at this time."
