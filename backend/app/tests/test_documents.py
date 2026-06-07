"""Tests for document endpoints."""
import pytest
from fastapi.testclient import TestClient
from io import BytesIO
from app.main import app

client = TestClient(app)


def test_upload_invalid_file_type():
    """Test uploading invalid file type."""
    file_content = b"This is a test file"
    files = {"file": ("test.txt", BytesIO(file_content), "text/plain")}

    response = client.post("/api/v1/documents/upload", files=files)
    assert response.status_code == 400
    assert "not allowed" in response.json()["detail"]


def test_upload_pdf():
    """Test uploading a PDF file."""
    file_content = b"%PDF-1.4 test content"
    files = {"file": ("test.pdf", BytesIO(file_content), "application/pdf")}

    response = client.post("/api/v1/documents/upload", files=files)
    assert response.status_code == 200
    data = response.json()
    assert data["filename"] == "test.pdf"
    assert data["status"] == "uploaded"
    assert "document_id" in data


def test_list_documents():
    """Test listing documents."""
    response = client.get("/api/v1/documents")
    assert response.status_code == 200
    data = response.json()
    assert "documents" in data
    assert "total" in data


def test_get_nonexistent_document():
    """Test getting non-existent document."""
    response = client.get("/api/v1/documents/nonexistent-id")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]
