"""Safety service for medical content validation."""
from app.core.logging import get_logger

logger = get_logger("services.safety")


class SafetyService:
    """Service for safety and compliance checks."""

    SAFETY_DISCLAIMER = (
        "⚠️ IMPORTANT DISCLAIMER: This is an AI-assisted educational tool and should NOT be used as a substitute "
        "for professional medical advice, diagnosis, or treatment. Always consult with a licensed healthcare provider "
        "for medical decisions. This system is for informational purposes only."
    )

    @staticmethod
    def validate_analysis(analysis_result: dict) -> dict:
        """Validate analysis for safety and compliance."""
        logger.info(f"Validating analysis: {analysis_result.get('analysis_id')}")

        # Add safety notice
        analysis_result["safety_notice"] = SafetyService.SAFETY_DISCLAIMER

        # Check for risky terms
        risky_terms = SafetyService._check_risky_terminology(
            analysis_result.get("explanation", "")
        )

        if risky_terms:
            logger.warning(f"Risky terminology detected: {risky_terms}")
            analysis_result["safety_warning"] = (
                "This analysis contains medical terminology that requires professional interpretation. "
                "Please do not use this for self-diagnosis."
            )

        logger.info("Analysis validation complete")
        return analysis_result

    @staticmethod
    def _check_risky_terminology(text: str) -> list[str]:
        """Check for potentially misleading terminology."""
        risky_terms = ["diagnosed", "prescribe", "treat", "cure"]
        found_terms = [term for term in risky_terms if term.lower() in text.lower()]
        return found_terms

    @staticmethod
    def get_disclaimer() -> str:
        """Get the safety disclaimer."""
        return SafetyService.SAFETY_DISCLAIMER
