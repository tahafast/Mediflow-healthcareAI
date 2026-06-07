"""Text processing and cleaning utilities."""
import re
from typing import List, Tuple, Optional
from enum import Enum


class TextCleaningStrategy(str, Enum):
    """Text cleaning strategies."""
    AGGRESSIVE = "aggressive"  # Remove most formatting
    MODERATE = "moderate"  # Keep structure
    MINIMAL = "minimal"  # Preserve formatting


class OCRNoiseRemover:
    """Remove common OCR artifacts and noise."""

    # Common OCR mistakes
    OCR_CORRECTIONS = {
        r'\b0\b(?=\D)': 'O',  # 0 to O in certain contexts
        r'l1': '1',  # l1 to 1
        r'rn': 'm',  # rn to m (context-sensitive)
        r'(?<=[a-z])\|(?=[a-z])': 'l',  # | to l
    }

    # OCR noise patterns
    NOISE_PATTERNS = [
        r'[^\w\s\-.:,()/&%°±~@#$]',  # Non-standard characters
        r'_{2,}',  # Multiple underscores
        r'\*{2,}',  # Multiple asterisks
    ]

    @staticmethod
    def remove_noise(text: str) -> str:
        """Remove OCR noise and artifacts."""
        # Remove null bytes
        text = text.replace('\x00', '')

        # Remove excessive control characters
        text = ''.join(char for char in text if ord(char) >= 32 or char in '\n\r\t')

        # Fix common OCR mistakes (context-aware)
        for pattern, replacement in OCRNoiseRemover.OCR_CORRECTIONS.items():
            text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)

        return text

    @staticmethod
    def normalize_whitespace(text: str) -> str:
        """Normalize whitespace while preserving structure."""
        # Replace tabs with spaces
        text = text.replace('\t', '    ')

        # Fix multiple spaces (but preserve indentation)
        lines = text.split('\n')
        normalized_lines = []

        for line in lines:
            # Preserve leading spaces for indentation, collapse internal spaces
            leading_spaces = len(line) - len(line.lstrip())
            stripped = line.lstrip()

            # Collapse multiple internal spaces to single space
            stripped = re.sub(r' {2,}', ' ', stripped)

            normalized_lines.append(' ' * leading_spaces + stripped)

        # Join and remove excessive blank lines
        text = '\n'.join(normalized_lines)
        text = re.sub(r'\n{3,}', '\n\n', text)

        return text

    @staticmethod
    def clean_text(text: str, strategy: TextCleaningStrategy = TextCleaningStrategy.MODERATE) -> str:
        """
        Clean text with specified strategy.

        Args:
            text: Raw text to clean
            strategy: Cleaning approach

        Returns:
            Cleaned text
        """
        # Step 1: Remove noise
        text = OCRNoiseRemover.remove_noise(text)

        # Step 2: Normalize whitespace
        text = OCRNoiseRemover.normalize_whitespace(text)

        # Step 3: Strategy-specific cleaning
        if strategy == TextCleaningStrategy.AGGRESSIVE:
            # Remove special formatting
            text = re.sub(r'[_~*^]', '', text)
            text = re.sub(r'-{3,}', '', text)

        elif strategy == TextCleaningStrategy.MINIMAL:
            # Preserve formatting, just normalize
            pass

        # Step 4: Fix broken words at line boundaries
        text = re.sub(r'(\w+)-\n(\w+)', r'\1\2', text)

        # Step 5: Remove trailing whitespace per line
        lines = text.split('\n')
        text = '\n'.join(line.rstrip() for line in lines)

        return text.strip()


class StructureDetector:
    """Detect document structure and layout patterns."""

    # Section header patterns
    HEADER_PATTERNS = [
        r'^(?:#{1,6})\s+(.+)$',  # Markdown headers
        r'^([A-Z][A-Z\s]{2,}):?$',  # ALL CAPS headers
        r'^(?:##|===)?\s*([A-Z][a-z\s]+?)(?:##|===)?:?$',  # Title case with optional separators
        r'^(?:-)?\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s*(?::|-)?$',  # Title case with separator
    ]

    # Section starter patterns
    SECTION_STARTERS = [
        r'(?:^|\n)\s*(?:Section|Chapter|Part|Article)\s*[:)]?',
        r'(?:^|\n)\s*(?:\d+\.|\d+\))\s+',  # Numbered sections
        r'(?:^|\n)\s*(?:[A-Z]\.|\([A-Z]\))\s+',  # Lettered sections
    ]

    @staticmethod
    def detect_headers(text: str) -> List[Tuple[int, str]]:
        """
        Detect potential section headers in text.

        Returns:
            List of (position, header_text) tuples
        """
        headers = []
        lines = text.split('\n')
        char_pos = 0

        for line in lines:
            line_stripped = line.strip()

            if line_stripped:  # Non-empty line
                for pattern in StructureDetector.HEADER_PATTERNS:
                    match = re.match(pattern, line_stripped)
                    if match:
                        header_text = match.group(1) if match.groups() else line_stripped
                        headers.append((char_pos, header_text.strip()))
                        break

            char_pos += len(line) + 1  # +1 for newline

        return headers

    @staticmethod
    def detect_tables(text: str) -> List[Tuple[int, int, str]]:
        """
        Detect potential tables in text.

        Returns:
            List of (start_pos, end_pos, table_type) tuples
        """
        tables = []
        lines = text.split('\n')
        char_pos = 0
        table_start = None
        table_type = None

        for i, line in enumerate(lines):
            # Pipe-delimited table
            if '|' in line and table_type != 'pipe':
                if table_start is None:
                    table_start = char_pos
                    table_type = 'pipe'

            # Space-aligned columns
            elif line.count('  ') >= 2 and table_type != 'spaced':
                if table_start is None:
                    table_start = char_pos
                    table_type = 'spaced'

            # End of table
            elif table_start is not None and (not line.strip() or not ('|' in line or line.count('  ') >= 2)):
                tables.append((table_start, char_pos, table_type or 'unknown'))
                table_start = None
                table_type = None

            char_pos += len(line) + 1

        # Close any open table
        if table_start is not None:
            tables.append((table_start, char_pos, table_type or 'unknown'))

        return tables

    @staticmethod
    def detect_structure(text: str) -> dict:
        """
        Detect overall document structure.

        Returns:
            Dictionary with structure analysis
        """
        return {
            'headers': StructureDetector.detect_headers(text),
            'tables': StructureDetector.detect_tables(text),
            'paragraph_count': len([p for p in text.split('\n\n') if p.strip()]),
            'list_items': len(re.findall(r'(?:^|\n)\s*[-•*]\s+', text)),
            'numbered_items': len(re.findall(r'(?:^|\n)\s*\d+\.\s+', text)),
        }


class MetadataExtractor:
    """Extract metadata from text using pattern matching."""

    # Common metadata patterns
    PATTERNS = {
        'patient_name': [
            r'Patient\s*(?:Name|:)?\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
            r'Name\s*:?\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
        ],
        'patient_id': [
            r'(?:Patient\s+)?(?:ID|#|MRN)\s*:?\s*([A-Z0-9]{4,})',
            r'(?:MRN|Medical\s+Record)\s*:?\s*([A-Z0-9]{4,})',
        ],
        'date': [
            r'(?:Date|Report Date)\s*:?\s*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})',
            r'(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})',
        ],
        'facility': [
            r'(?:Facility|Hospital|Lab)\s*:?\s*([A-Z][^,\n]*)',
            r'from\s+([A-Z][^,\n]*(?:Hospital|Lab|Center|Clinic))',
        ],
        'provider': [
            r'(?:Provider|Physician|Doctor)\s*:?\s*(?:Dr\.?\s+)?([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
        ],
    }

    @staticmethod
    def extract_metadata(text: str) -> dict:
        """
        Extract metadata from text.

        Returns:
            Dictionary with extracted metadata
        """
        metadata = {}

        for field, patterns in MetadataExtractor.PATTERNS.items():
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
                if match:
                    metadata[field] = match.group(1).strip()
                    break

        return metadata
