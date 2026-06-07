"""Pydantic models for DocumentAgent output."""
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime


class DocumentSection(BaseModel):
    """A detected section within the document."""

    name: str = Field(..., description="Section name (e.g., 'Physical Examination')")
    content: str = Field(..., description="Section content")
    start_position: int = Field(..., description="Character position in original text")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Detection confidence 0-1")
    type: Optional[str] = Field(None, description="Section type (e.g., 'header', 'body', 'summary')")


class MedicalSpecialty(BaseModel):
    """Detected medical specialty."""

    specialty: str = Field(..., description="Specialty name (e.g., 'Hematology')")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence 0-1")
    evidence: List[str] = Field(default_factory=list, description="Why this specialty was detected")


class TestCategory(BaseModel):
    """Detected medical test category."""

    category: str = Field(..., description="Category (e.g., 'Complete Blood Count')")
    tests: List[str] = Field(default_factory=list, description="Specific tests in this category")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence 0-1")


class DocumentMetadata(BaseModel):
    """Document metadata extracted during preprocessing."""

    patient_name: Optional[str] = None
    patient_id: Optional[str] = None
    report_date: Optional[datetime] = None
    facility: Optional[str] = None
    provider_name: Optional[str] = None
    provider_id: Optional[str] = None
    document_date: Optional[datetime] = None
    extracted_phone: Optional[str] = None
    extracted_email: Optional[str] = None
    custom_fields: Dict[str, Any] = Field(default_factory=dict)


class DocumentAnalysis(BaseModel):
    """Complete document analysis output."""

    document_id: str = Field(..., description="Unique document identifier")
    document_type: str = Field(..., description="Type of document (e.g., 'CBC Report', 'Discharge Summary')")
    medical_specialties: List[MedicalSpecialty] = Field(
        default_factory=list, description="Detected medical specialties"
    )
    test_categories: List[TestCategory] = Field(
        default_factory=list, description="Detected test/report categories"
    )
    sections: List[DocumentSection] = Field(
        default_factory=list, description="Detected document sections"
    )
    summary: str = Field(..., description="AI-generated document summary")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Overall analysis confidence")
    metadata: DocumentMetadata = Field(default_factory=DocumentMetadata)
    raw_text_length: int = Field(..., description="Original text length in characters")
    cleaned_text_length: int = Field(..., description="Cleaned text length in characters")
    processing_notes: List[str] = Field(default_factory=list, description="Processing notes and warnings")
    analysis_timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "document_id": "550e8400-e29b-41d4-a716-446655440000",
                "document_type": "Complete Blood Count (CBC) Report",
                "medical_specialties": [
                    {
                        "specialty": "Hematology",
                        "confidence": 0.95,
                        "evidence": ["RBC", "WBC", "Hemoglobin", "Hematocrit"],
                    }
                ],
                "test_categories": [
                    {
                        "category": "Complete Blood Count",
                        "tests": ["RBC", "WBC", "Platelets", "Hemoglobin"],
                        "confidence": 0.98,
                    }
                ],
                "sections": [
                    {
                        "name": "Test Results",
                        "content": "RBC: 4.5 million...",
                        "start_position": 150,
                        "confidence": 0.92,
                        "type": "body",
                    }
                ],
                "summary": "Complete blood count showing normal values...",
                "confidence": 0.93,
                "metadata": {
                    "patient_name": "John Doe",
                    "report_date": "2024-01-15",
                    "facility": "Central Lab",
                },
                "raw_text_length": 2500,
                "cleaned_text_length": 2400,
                "processing_notes": [],
                "analysis_timestamp": "2024-01-15T10:30:00Z",
            }
        }
