"""Document service for document management."""
from typing import Optional
from pathlib import Path
from datetime import datetime
from app.utils.file_utils import (
    save_uploaded_file,
    get_file_size_mb,
    validate_file_size,
)
from app.core.logging import get_logger

logger = get_logger("services.document")

# In-memory document store (replace with database in production)
DOCUMENTS_DB = {}


class DocumentService:
    """Service for document operations."""

    @staticmethod
    def upload_document(file_content: bytes, filename: str) -> dict:
        """Upload and store a document."""
        logger.info(f"Uploading document: {filename}")

        # Validate size
        if not validate_file_size(len(file_content)):
            raise ValueError("File size exceeds maximum allowed")

        # Save file
        document_id, file_path = save_uploaded_file(file_content, filename)

        # Store metadata
        doc_metadata = {
            "document_id": document_id,
            "filename": filename,
            "file_path": file_path,
            "content_type": f"application/{filename.split('.')[-1]}",
            "size_bytes": len(file_content),
            "status": "uploaded",
            "uploaded_at": datetime.utcnow(),
        }

        DOCUMENTS_DB[document_id] = doc_metadata
        logger.info(f"Document uploaded successfully: {document_id}")

        return doc_metadata

    @staticmethod
    def get_document(document_id: str) -> Optional[dict]:
        """Retrieve document metadata."""
        logger.info(f"Retrieving document: {document_id}")
        doc = DOCUMENTS_DB.get(document_id)

        if not doc:
            logger.warning(f"Document not found: {document_id}")
            return None

        return doc

    @staticmethod
    def get_document_file_path(document_id: str) -> Optional[str]:
        """Get the file path for a document."""
        doc = DocumentService.get_document(document_id)
        if doc:
            return doc.get("file_path")
        return None

    @staticmethod
    def list_documents() -> list[dict]:
        """List all documents."""
        logger.info("Listing all documents")
        return list(DOCUMENTS_DB.values())

    @staticmethod
    def update_document_status(document_id: str, status: str) -> Optional[dict]:
        """Update document status."""
        if document_id not in DOCUMENTS_DB:
            return None

        DOCUMENTS_DB[document_id]["status"] = status
        logger.info(f"Document status updated: {document_id} -> {status}")
        return DOCUMENTS_DB[document_id]
