"""Production-grade DocumentAgent with hybrid architecture."""
from typing import Optional
from datetime import datetime
from app.core.logging import get_logger
from app.agents.document.models import (
    DocumentAnalysis,
    DocumentSection,
    MedicalSpecialty,
    TestCategory,
    DocumentMetadata,
)
from app.agents.document.preprocessor import DocumentPreprocessor, SectionDetectionStrategy
from app.agents.document.llm.base import BaseLLMProvider
from app.agents.document.llm.factory import LLMProviderFactory

logger = get_logger("agents.document")


class DocumentAgent:
    """
    Production-grade document analysis agent using hybrid architecture.

    Architecture:
    - Layer 1: Deterministic preprocessing (fast, reliable)
    - Layer 2: LLM-powered understanding (intelligent, generalizable)

    Responsibilities:
    - Clean OCR/PDF extracted text
    - Normalize formatting
    - Detect document type (generic, no hardcoded types)
    - Identify document sections intelligently
    - Extract test categories dynamically
    - Prepare structured context for downstream agents
    """

    def __init__(
        self,
        llm_provider: Optional[BaseLLMProvider] = None,
        aggressive_cleaning: bool = False,
    ):
        """
        Initialize DocumentAgent.

        Args:
            llm_provider: LLM provider instance (if None, created from config)
            aggressive_cleaning: Use aggressive OCR cleaning
        """
        self.llm_provider = llm_provider or LLMProviderFactory.create_provider()
        self.preprocessor = DocumentPreprocessor(aggressive_cleaning=aggressive_cleaning)
        self.logger = get_logger("agents.document.agent")

        self.logger.info(f"DocumentAgent initialized with LLM: {self.llm_provider.get_provider_name()}")

    async def analyze(self, document_id: str, raw_text: str) -> DocumentAnalysis:
        """
        Analyze a medical document end-to-end.

        Args:
            document_id: Unique document identifier
            raw_text: Raw OCR/PDF extracted text

        Returns:
            Complete document analysis with structured output

        Raises:
            Exception: If analysis fails at any layer
        """
        self.logger.info(f"Starting document analysis: {document_id}")

        try:
            # === LAYER 1: DETERMINISTIC PREPROCESSING ===
            preprocessed = await self.preprocessor.preprocess(document_id, raw_text)

            self.logger.info(
                f"Preprocessing complete: {preprocessed.text_stats['cleaned_length']} chars, "
                f"{len(preprocessed.detected_sections_hints)} section hints"
            )

            # === LAYER 2: LLM-POWERED UNDERSTANDING ===

            # Step 1: Classify document
            classification = await self.llm_provider.classify_document(
                cleaned_text=preprocessed.cleaned_text,
                metadata=preprocessed.metadata,
                section_hints=preprocessed.detected_sections_hints,
            )

            self.logger.info(
                f"Document classified as: {classification.document_type} "
                f"(confidence: {classification.confidence:.2%})"
            )

            # Step 2: Detect sections
            section_data = await self.llm_provider.extract_sections(
                cleaned_text=preprocessed.cleaned_text,
                section_hints=preprocessed.detected_sections_hints,
                document_type=classification.document_type,
            )

            sections = self._process_sections(
                section_data, preprocessed.cleaned_text
            )

            self.logger.info(f"Detected {len(sections)} sections")

            # Step 3: Build metadata
            metadata = self._build_metadata(preprocessed.metadata)

            # Step 4: Construct final analysis
            analysis = DocumentAnalysis(
                document_id=document_id,
                document_type=classification.document_type,
                medical_specialties=[
                    MedicalSpecialty(
                        specialty=spec['specialty'],
                        confidence=spec['confidence'],
                        evidence=spec.get('evidence', []),
                    )
                    for spec in classification.medical_specialties
                ],
                test_categories=[
                    TestCategory(
                        category=cat['category'],
                        tests=cat.get('tests', []),
                        confidence=cat['confidence'],
                    )
                    for cat in classification.test_categories
                ],
                sections=sections,
                summary=classification.summary,
                confidence=classification.confidence,
                metadata=metadata,
                raw_text_length=preprocessed.text_stats['raw_length'],
                cleaned_text_length=preprocessed.text_stats['cleaned_length'],
                processing_notes=preprocessed.processing_warnings,
            )

            self.logger.info(f"Document analysis complete: {document_id}")

            return analysis

        except Exception as e:
            self.logger.error(f"Document analysis failed: {str(e)}", exc_info=True)
            raise

    async def validate_document(self, document_id: str, raw_text: str) -> dict:
        """
        Validate document structure and quality.

        Args:
            document_id: Unique document identifier
            raw_text: Raw document text

        Returns:
            Validation report with recommendations
        """
        self.logger.info(f"Validating document: {document_id}")

        # Preprocess
        preprocessed = await self.preprocessor.preprocess(document_id, raw_text)

        # Get validation from LLM
        validation = await self.llm_provider.validate_structure(preprocessed.cleaned_text)

        return {
            "document_id": document_id,
            "is_valid": len(preprocessed.processing_warnings) == 0,
            "warnings": preprocessed.processing_warnings,
            "text_stats": preprocessed.text_stats,
            "validation_details": validation,
            "timestamp": datetime.utcnow().isoformat(),
        }

    @staticmethod
    def _process_sections(
        section_data: list, cleaned_text: str
    ) -> list[DocumentSection]:
        """
        Process raw section data into DocumentSection objects.

        Args:
            section_data: Raw section data from LLM
            cleaned_text: Original cleaned text for position tracking

        Returns:
            List of DocumentSection objects
        """
        sections = []

        for section_info in section_data:
            # Extract content from cleaned text if position is provided
            content = section_info.get('content', '')

            section = DocumentSection(
                name=section_info.get('name', 'Unknown'),
                content=content,
                start_position=section_info.get('start_position', 0),
                confidence=section_info.get('confidence', 0.5),
                type=section_info.get('type', None),
            )

            sections.append(section)

        return sections

    @staticmethod
    def _build_metadata(extracted_metadata: dict) -> DocumentMetadata:
        """Build DocumentMetadata from extracted fields."""
        return DocumentMetadata(
            patient_name=extracted_metadata.get('patient_name'),
            patient_id=extracted_metadata.get('patient_id'),
            facility=extracted_metadata.get('facility'),
            provider_name=extracted_metadata.get('provider'),
        )


class DocumentAgentConfig:
    """Configuration for DocumentAgent."""

    def __init__(
        self,
        llm_provider_name: Optional[str] = None,
        aggressive_cleaning: bool = False,
        max_text_length: int = 100000,
    ):
        """
        Initialize configuration.

        Args:
            llm_provider_name: Name of LLM provider to use
            aggressive_cleaning: Use aggressive OCR cleaning
            max_text_length: Maximum text length to process
        """
        self.llm_provider_name = llm_provider_name
        self.aggressive_cleaning = aggressive_cleaning
        self.max_text_length = max_text_length

    def create_agent(self) -> DocumentAgent:
        """Create configured DocumentAgent."""
        llm_provider = (
            LLMProviderFactory.create_provider(self.llm_provider_name)
            if self.llm_provider_name
            else LLMProviderFactory.create_provider()
        )

        return DocumentAgent(
            llm_provider=llm_provider,
            aggressive_cleaning=self.aggressive_cleaning,
        )
