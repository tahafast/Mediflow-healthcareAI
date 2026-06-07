"""Integration tests for DocumentAgent in analysis pipeline."""
import pytest
import asyncio
from fastapi.testclient import TestClient
from io import BytesIO
from app.main import app
from app.services.analysis_service import AnalysisService

client = TestClient(app)


@pytest.mark.asyncio
async def test_analysis_pipeline_integration():
    """Test complete analysis pipeline with DocumentAgent."""
    # 1. Upload document
    file_content = b"%PDF-1.4 test\n\nCOMPLETE BLOOD COUNT\nHemoglobin: 14.2 g/dL\nWBC: 7.5 K/uL"
    files = {"file": ("test_cbc.pdf", BytesIO(file_content), "application/pdf")}

    response = client.post("/api/v1/documents/upload", files=files)
    assert response.status_code == 200
    document_id = response.json()["document_id"]
    print(f"Document uploaded: {document_id}")

    # 2. Analyze document (async endpoint)
    response = client.post(f"/api/v1/analysis/{document_id}")
    assert response.status_code == 200
    analysis = response.json()
    print(f"Analysis complete: {analysis['analysis_id']}")

    # Verify response structure
    assert "analysis_id" in analysis
    assert "document_id" in analysis
    assert "document_type" in analysis
    assert "extracted_text" in analysis
    assert "medical_specialties" in analysis
    assert "test_categories" in analysis
    assert "medical_entities" in analysis
    assert "abnormal_flags" in analysis
    assert "explanation" in analysis
    assert "safety_notice" in analysis

    print(f"✓ Document type: {analysis['document_type']}")
    print(f"✓ Specialties: {[s['specialty'] for s in analysis['medical_specialties']]}")
    print(f"✓ Entities: {len(analysis['medical_entities'])}")


@pytest.mark.asyncio
async def test_empty_document_handling():
    """Test error handling for empty documents."""
    # Try to analyze non-existent document
    response = client.post("/api/v1/analysis/nonexistent-doc")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_analysis_retrieval():
    """Test retrieving previously completed analysis."""
    # Upload and analyze
    file_content = b"LFT Report\nAST: 35 U/L"
    files = {"file": ("test_lft.pdf", BytesIO(file_content), "application/pdf")}

    upload_response = client.post("/api/v1/documents/upload", files=files)
    document_id = upload_response.json()["document_id"]

    analysis_response = client.post(f"/api/v1/analysis/{document_id}")
    analysis_id = analysis_response.json()["analysis_id"]

    # Retrieve analysis
    retrieve_response = client.get(f"/api/v1/analysis/{analysis_id}")
    assert retrieve_response.status_code == 200
    retrieved = retrieve_response.json()
    assert retrieved["analysis_id"] == analysis_id


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
