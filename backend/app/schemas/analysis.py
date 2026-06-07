"""Pydantic schemas for analysis endpoints."""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class AnalysisRequest(BaseModel):
    """Schema for analysis request."""

    document_id: str = Field(..., description="Document to analyze")


class MedicalEntity(BaseModel):
    """Extracted medical entity."""

    entity: str = Field(..., description="Entity name")
    value: str = Field(..., description="Entity value")
    confidence: float = Field(..., description="Confidence score 0-1")


class AbnormalFlag(BaseModel):
    """Abnormal finding flag."""

    flag: str = Field(..., description="Abnormal finding")
    severity: str = Field(..., description="low, medium, high")
    recommendation: str = Field(..., description="Recommended action")


class MedicalSpecialty(BaseModel):
    """Detected medical specialty from DocumentAgent."""

    specialty: str = Field(..., description="Specialty name")
    confidence: float = Field(..., description="Confidence 0-1")
    evidence: Optional[List[str]] = Field(None, description="Why detected")


class TestCategory(BaseModel):
    """Detected test category from DocumentAgent."""

    category: str = Field(..., description="Test category name")
    tests: Optional[List[str]] = Field(None, description="Individual tests")
    confidence: float = Field(..., description="Confidence 0-1")


class AnalysisResponse(BaseModel):
    """Schema for analysis response."""

    analysis_id: str = Field(..., description="Unique analysis identifier")
    document_id: str
    document_type: str = Field(
        default="Unknown",
        description="Document type detected by DocumentAgent"
    )
    medical_specialties: List[MedicalSpecialty] = Field(
        default_factory=list,
        description="Medical specialties detected"
    )
    test_categories: List[TestCategory] = Field(
        default_factory=list,
        description="Test categories detected"
    )
    extracted_text: str = Field(..., description="Extracted text from document")
    medical_entities: List[MedicalEntity] = Field(
        default_factory=list, description="Extracted medical entities"
    )
    abnormal_flags: List[AbnormalFlag] = Field(
        default_factory=list, description="Abnormal findings"
    )
    explanation: str = Field(..., description="Plain-language explanation")
    safety_notice: str = Field(
        default="This is an AI-assisted educational tool and should not replace professional medical advice.",
        description="Safety disclaimer",
    )
    created_at: datetime = Field(..., description="Analysis timestamp")

    class Config:
        json_schema_extra = {
            "example": {
                "analysis_id": "660e8400-e29b-41d4-a716-446655440000",
                "document_id": "550e8400-e29b-41d4-a716-446655440000",
                "document_type": "Complete Blood Count (CBC) Report",
                "medical_specialties": [
                    {
                        "specialty": "Hematology",
                        "confidence": 0.95,
                        "evidence": ["RBC", "WBC", "Hemoglobin"],
                    }
                ],
                "test_categories": [
                    {
                        "category": "Complete Blood Count",
                        "tests": ["RBC", "WBC", "Hemoglobin"],
                        "confidence": 0.98,
                    }
                ],
                "extracted_text": "CBC Report...",
                "medical_entities": [
                    {"entity": "Hemoglobin", "value": "14.2 g/dL", "confidence": 0.92}
                ],
                "abnormal_flags": [],
                "explanation": "Results indicate...",
                "safety_notice": "Educational tool only...",
                "created_at": "2024-01-15T10:35:00Z",
            }
        }
