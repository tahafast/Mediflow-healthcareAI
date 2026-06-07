"""Safety and compliance agent."""
from typing import Any, Dict
from app.core.logging import get_logger
from app.services.safety_service import SafetyService

logger = get_logger("agents.safety")


class SafetyAgent:
    """Agent for safety checks and compliance validation."""

    @staticmethod
    async def validate_analysis(analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Validate analysis for safety and compliance."""
        logger.info("Running safety validation")

        # Apply safety checks
        validated_analysis = SafetyService.validate_analysis(analysis)

        # Check for risky language
        risks = SafetyAgent._check_for_risks(analysis)

        if risks:
            logger.warning(f"Safety risks detected: {risks}")
            validated_analysis["safety_risks"] = risks

        logger.info("Safety validation complete")
        return validated_analysis

    @staticmethod
    def _check_for_risks(analysis: Dict[str, Any]) -> list[str]:
        """Check analysis for risky statements."""
        risks = []

        explanation = analysis.get("explanation", "").lower()

        risky_phrases = [
            "will definitely",
            "you have",
            "you need to",
            "start taking",
        ]

        for phrase in risky_phrases:
            if phrase in explanation:
                risks.append(f"Potentially risky phrase: '{phrase}'")

        return risks
