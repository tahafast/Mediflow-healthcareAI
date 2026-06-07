"""Validation utilities."""
from app.core.config import get_settings

settings = get_settings()


def validate_file_size(file_size_bytes: int) -> bool:
    """Validate file size against max allowed."""
    max_bytes = settings.MAX_FILE_SIZE_MB * 1024 * 1024
    return file_size_bytes <= max_bytes


def validate_document_id(document_id: str) -> bool:
    """Validate document ID format."""
    if not document_id or len(document_id) == 0:
        return False
    return True


def validate_analysis_id(analysis_id: str) -> bool:
    """Validate analysis ID format."""
    if not analysis_id or len(analysis_id) == 0:
        return False
    return True
