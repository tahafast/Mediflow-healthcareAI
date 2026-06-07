"""Layer 1: Deterministic preprocessing of documents."""
import re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from app.core.logging import get_logger
from app.agents.document.utils.text_processors import (
    OCRNoiseRemover,
    TextCleaningStrategy,
    StructureDetector,
    MetadataExtractor,
)

logger = get_logger("agents.document.preprocessor")


@dataclass
class PreprocessedDocument:
    """Output of preprocessing layer."""

    document_id: str
    raw_text: str
    cleaned_text: str
    structure: Dict[str, Any]
    metadata: Dict[str, Any]
    detected_sections_hints: List[str]
    text_stats: Dict[str, Any]
    processing_warnings: List[str]


class DocumentPreprocessor:
    """
    Layer 1: Deterministic preprocessing without semantic understanding.

    Responsibilities:
    - Clean OCR noise
    - Normalize formatting
    - Detect document structure
    - Extract metadata patterns
    - Prepare for Layer 2 LLM analysis
    """

    def __init__(self, aggressive_cleaning: bool = False):
        """
        Initialize preprocessor.

        Args:
            aggressive_cleaning: Use aggressive OCR cleaning
        """
        self.strategy = (
            TextCleaningStrategy.AGGRESSIVE
            if aggressive_cleaning
            else TextCleaningStrategy.MODERATE
        )
        self.logger = get_logger("agents.document.preprocessor")

    async def preprocess(self, document_id: str, raw_text: str) -> PreprocessedDocument:
        """
        Preprocess document with deterministic approach.

        Args:
            document_id: Unique document identifier
            raw_text: Raw OCR/PDF extracted text

        Returns:
            PreprocessedDocument with cleaned text and analysis hints
        """
        self.logger.info(f"Preprocessing document: {document_id}")

        try:
            # Step 1: Clean text
            cleaned_text = OCRNoiseRemover.clean_text(raw_text, strategy=self.strategy)
            self.logger.debug(f"Text cleaned: {len(raw_text)} -> {len(cleaned_text)} chars")

            # Step 2: Detect structure
            structure = StructureDetector.detect_structure(cleaned_text)
            self.logger.debug(f"Structure detected: {structure}")

            # Step 3: Extract metadata
            metadata = MetadataExtractor.extract_metadata(cleaned_text)
            self.logger.debug(f"Metadata extracted: {list(metadata.keys())}")

            # Step 4: Detect section hints
            section_hints = self._extract_section_hints(cleaned_text, structure)
            self.logger.debug(f"Section hints: {section_hints}")

            # Step 5: Calculate text statistics
            text_stats = self._calculate_text_stats(raw_text, cleaned_text)

            # Step 6: Check for potential issues
            warnings = self._check_for_issues(raw_text, cleaned_text)

            result = PreprocessedDocument(
                document_id=document_id,
                raw_text=raw_text,
                cleaned_text=cleaned_text,
                structure=structure,
                metadata=metadata,
                detected_sections_hints=section_hints,
                text_stats=text_stats,
                processing_warnings=warnings,
            )

            self.logger.info(f"Preprocessing complete: {document_id}")
            return result

        except Exception as e:
            self.logger.error(f"Preprocessing failed: {str(e)}", exc_info=True)
            raise

    @staticmethod
    def _extract_section_hints(text: str, structure: Dict[str, Any]) -> List[str]:
        """
        Extract hints about likely sections for Layer 2.

        Returns:
            List of section name hints (not final section names)
        """
        hints = []

        # Extract from detected headers
        headers = structure.get('headers', [])
        for _, header_text in headers:
            # Clean and normalize
            hint = header_text.lower().strip(':.-_')
            if len(hint) > 2 and len(hint) < 100:
                hints.append(hint)

        # Look for common section patterns
        patterns = {
            'patient_info': r'(?:patient|demographics?|personal)\s+(?:information|data)',
            'vital_signs': r'(?:vital|vitals|signs)',
            'findings': r'(?:findings?|findings)',
            'results': r'(?:results?|test results)',
            'impression': r'(?:impression|assessment)',
            'diagnosis': r'(?:diagnosis|diagnoses)',
            'treatment': r'(?:treatment|medications|prescriptions)',
            'notes': r'(?:notes|comments|remarks)',
            'recommendations': r'(?:recommendations|suggestions)',
        }

        for category, pattern in patterns.items():
            if re.search(pattern, text, re.IGNORECASE):
                hints.append(category)

        return list(set(hints))  # Remove duplicates

    @staticmethod
    def _calculate_text_stats(raw_text: str, cleaned_text: str) -> Dict[str, Any]:
        """Calculate text statistics."""
        return {
            'raw_length': len(raw_text),
            'cleaned_length': len(cleaned_text),
            'lines': len(cleaned_text.split('\n')),
            'words': len(cleaned_text.split()),
            'paragraphs': len([p for p in cleaned_text.split('\n\n') if p.strip()]),
            'noise_removed_chars': len(raw_text) - len(cleaned_text),
            'noise_ratio': (len(raw_text) - len(cleaned_text)) / len(raw_text)
            if raw_text
            else 0,
        }

    @staticmethod
    def _check_for_issues(raw_text: str, cleaned_text: str) -> List[str]:
        """Check for potential issues during preprocessing."""
        warnings = []

        # Check if too much text was removed (potential data loss)
        if len(cleaned_text) < len(raw_text) * 0.5:
            warnings.append("Warning: More than 50% of text was removed during cleaning")

        # Check for very short documents
        if len(cleaned_text) < 100:
            warnings.append("Warning: Document is very short (< 100 characters)")

        # Check for encoding issues
        if '\ufffd' in raw_text:
            warnings.append("Warning: Unicode replacement characters detected")

        # Check for low printable character ratio
        printable = sum(1 for c in raw_text if c.isprintable())
        if printable / len(raw_text) < 0.8:
            warnings.append("Warning: Low ratio of printable characters")

        return warnings


class SectionDetectionStrategy:
    """
    Intelligent section detection using pattern matching and heuristics.

    This is used to provide hints to Layer 2 LLM, not final sections.
    """

    @staticmethod
    def detect_probable_sections(
        cleaned_text: str, structure: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Detect probable sections based on layout and patterns.

        Returns:
            List of section candidates with confidence scores
        """
        candidates = []

        # Strategy 1: Use detected headers
        headers = structure.get('headers', [])
        for pos, header in headers:
            candidates.append(
                {
                    'name': header,
                    'position': pos,
                    'confidence': 0.9,
                    'method': 'header_detection',
                }
            )

        # Strategy 2: Find colon-based labels
        colon_labels = re.finditer(
            r'^([^:\n]+):\s*(.+?)(?=\n[A-Z]|\Z)',
            cleaned_text,
            re.MULTILINE | re.DOTALL,
        )

        for match in colon_labels:
            label = match.group(1).strip()
            if 5 < len(label) < 50:  # Reasonable label length
                candidates.append(
                    {
                        'name': label,
                        'position': match.start(),
                        'confidence': 0.7,
                        'method': 'colon_label',
                    }
                )

        # Strategy 3: Detect semantic groupings (repeated formatting)
        # Look for consistently formatted lines that might indicate a section
        consistent_patterns = re.finditer(
            r'^  [A-Z][a-z]+.*?:\s*\S+', cleaned_text, re.MULTILINE
        )

        section_groups = {}
        for match in consistent_patterns:
            key = match.group()[:30]  # Group similar patterns
            if key not in section_groups:
                section_groups[key] = []
            section_groups[key].append(match.start())

        for key, positions in section_groups.items():
            if len(positions) >= 3:  # Repeated pattern
                candidates.append(
                    {
                        'name': 'Table or Data Section',
                        'position': min(positions),
                        'confidence': 0.6,
                        'method': 'repeated_pattern',
                    }
                )

        # Sort by position and deduplicate nearby candidates
        candidates.sort(key=lambda x: x['position'])
        deduplicated = SectionDetectionStrategy._deduplicate_nearby(candidates)

        return deduplicated

    @staticmethod
    def _deduplicate_nearby(candidates: List[Dict[str, Any]], min_distance: int = 100):
        """Remove candidates that are too close to higher-confidence ones."""
        if not candidates:
            return []

        deduplicated = [candidates[0]]

        for candidate in candidates[1:]:
            last = deduplicated[-1]
            if candidate['position'] - last['position'] > min_distance:
                deduplicated.append(candidate)
            elif candidate['confidence'] > last['confidence']:
                deduplicated[-1] = candidate

        return deduplicated
