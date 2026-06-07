"""Pydantic schemas for report endpoints."""
from pydantic import BaseModel, Field
from datetime import datetime


class ReportResponse(BaseModel):
    """Schema for report response."""

    report_id: str = Field(..., description="Unique report identifier")
    analysis_id: str
    document_id: str
    summary: str = Field(..., description="Report summary")
    medical_findings: str = Field(..., description="Medical findings section")
    clinical_notes: str = Field(..., description="Clinical notes section")
    recommendations: str = Field(..., description="Recommendations section")
    created_at: datetime = Field(..., description="Report creation timestamp")


class ReportListResponse(BaseModel):
    """Schema for report list."""

    reports: list[ReportResponse]
    total: int
