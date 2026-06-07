"""Document management endpoints."""
from fastapi import APIRouter, File, UploadFile, HTTPException
from datetime import datetime
from app.schemas.document import DocumentUploadResponse, DocumentResponse
from app.services.document_service import DocumentService
from app.utils.validators import validate_file_size
from app.utils.file_utils import is_allowed_file, get_file_size_mb
from app.core.logging import get_logger

logger = get_logger("api.documents")
router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentUploadResponse, name="Upload Document")
async def upload_document(file: UploadFile = File(...)):
    """Upload a medical document (PDF, PNG, JPG, JPEG)."""
    logger.info(f"Upload request for: {file.filename}")

    # Validate file type
    if not is_allowed_file(file.filename):
        logger.warning(f"Invalid file type: {file.filename}")
        raise HTTPException(
            status_code=400,
            detail=f"File type not allowed. Allowed: PDF, PNG, JPG, JPEG",
        )

    # Read file
    content = await file.read()

    # Validate size
    if not validate_file_size(len(content)):
        logger.warning(f"File too large: {file.filename}")
        raise HTTPException(
            status_code=413,
            detail="File size exceeds maximum allowed (50 MB)",
        )

    try:
        # Upload document
        doc_metadata = DocumentService.upload_document(content, file.filename)

        return DocumentUploadResponse(
            document_id=doc_metadata["document_id"],
            filename=doc_metadata["filename"],
            content_type=doc_metadata["content_type"],
            size_mb=get_file_size_mb(doc_metadata["size_bytes"]),
            status=doc_metadata["status"],
            uploaded_at=doc_metadata["uploaded_at"],
        )

    except Exception as e:
        logger.error(f"Upload failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Upload failed")


@router.get("/{document_id}", response_model=DocumentResponse, name="Get Document")
async def get_document(document_id: str):
    """Get document metadata."""
    logger.info(f"Get document: {document_id}")

    doc = DocumentService.get_document(document_id)
    if not doc:
        logger.warning(f"Document not found: {document_id}")
        raise HTTPException(status_code=404, detail="Document not found")

    return DocumentResponse(
        document_id=doc["document_id"],
        filename=doc["filename"],
        content_type=doc["content_type"],
        size_mb=get_file_size_mb(doc["size_bytes"]),
        status=doc["status"],
        uploaded_at=doc["uploaded_at"],
    )


@router.get("", name="List Documents")
async def list_documents():
    """List all documents."""
    logger.info("Listing documents")

    docs = DocumentService.list_documents()
    documents = [
        DocumentResponse(
            document_id=doc["document_id"],
            filename=doc["filename"],
            content_type=doc["content_type"],
            size_mb=get_file_size_mb(doc["size_bytes"]),
            status=doc["status"],
            uploaded_at=doc["uploaded_at"],
        )
        for doc in docs
    ]

    return {
        "documents": documents,
        "total": len(documents),
    }
