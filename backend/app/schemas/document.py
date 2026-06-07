"""Pydantic schemas for document endpoints."""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class DocumentUploadResponse(BaseModel):
    """Schema for document upload response."""

    document_id: str = Field(..., description="Unique document identifier")
    filename: str = Field(..., description="Original filename")
    content_type: str = Field(..., description="MIME type")
    size_mb: float = Field(..., description="File size in MB")
    status: str = Field(default="uploaded", description="Upload status")
    uploaded_at: datetime = Field(..., description="Upload timestamp")


class DocumentResponse(BaseModel):
    """Schema for document retrieval."""

    document_id: str
    filename: str
    content_type: str
    size_mb: float
    status: str
    uploaded_at: datetime


class DocumentListResponse(BaseModel):
    """Schema for document list."""

    documents: list[DocumentResponse]
    total: int
