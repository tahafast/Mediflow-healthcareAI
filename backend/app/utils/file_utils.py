"""File utilities for upload handling."""
import os
import uuid
from pathlib import Path
from app.core.config import get_settings

settings = get_settings()


def generate_document_id() -> str:
    """Generate a unique document ID."""
    return str(uuid.uuid4())


def get_upload_dir() -> Path:
    """Get or create upload directory."""
    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)
    return upload_dir


def get_file_extension(filename: str) -> str:
    """Extract file extension."""
    return filename.rsplit(".", 1)[1].lower() if "." in filename else ""


def is_allowed_file(filename: str) -> bool:
    """Check if file type is allowed."""
    ext = get_file_extension(filename)
    return ext in settings.ALLOWED_EXTENSIONS


def save_uploaded_file(file_content: bytes, original_filename: str) -> tuple[str, str]:
    """Save uploaded file and return document_id and saved path."""
    if not is_allowed_file(original_filename):
        raise ValueError(f"File type not allowed: {original_filename}")

    document_id = generate_document_id()
    ext = get_file_extension(original_filename)
    saved_filename = f"{document_id}.{ext}"

    upload_dir = get_upload_dir()
    file_path = upload_dir / saved_filename

    with open(file_path, "wb") as f:
        f.write(file_content)

    return document_id, str(file_path)


def get_file_size_mb(file_bytes: int) -> float:
    """Convert bytes to MB."""
    return file_bytes / (1024 * 1024)


def delete_file(file_path: str) -> bool:
    """Delete a file."""
    try:
        Path(file_path).unlink()
        return True
    except Exception:
        return False
