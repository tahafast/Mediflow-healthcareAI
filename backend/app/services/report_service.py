"""Report service for generating medical reports."""
import uuid
from datetime import datetime
from typing import Optional
from app.services.analysis_service import AnalysisService
from app.core.logging import get_logger

logger = get_logger("services.report")

# In-memory report store (replace with database in production)
REPORTS_DB = {}


class ReportService:
    """Service for report generation."""

    @staticmethod
    def generate_report(analysis_id: str) -> dict:
        """Generate a comprehensive report from analysis."""
        logger.info(f"Generating report for analysis: {analysis_id}")

        # Get analysis
        analysis = AnalysisService.get_analysis(analysis_id)
        if not analysis:
            raise ValueError(f"Analysis not found: {analysis_id}")

        # Generate report sections
        report_id = str(uuid.uuid4())
        report = {
            "report_id": report_id,
            "analysis_id": analysis_id,
            "document_id": analysis.get("document_id"),
            "summary": ReportService._generate_summary(analysis),
            "medical_findings": ReportService._format_medical_findings(analysis),
            "clinical_notes": ReportService._generate_clinical_notes(analysis),
            "recommendations": ReportService._generate_recommendations(analysis),
            "created_at": datetime.utcnow(),
        }

        REPORTS_DB[report_id] = report
        logger.info(f"Report generated: {report_id}")
        return report

    @staticmethod
    def get_report(report_id: str) -> Optional[dict]:
        """Retrieve a report."""
        logger.info(f"Retrieving report: {report_id}")
        return REPORTS_DB.get(report_id)

    @staticmethod
    def get_reports_by_analysis(analysis_id: str) -> list[dict]:
        """Get all reports for an analysis."""
        reports = [r for r in REPORTS_DB.values() if r["analysis_id"] == analysis_id]
        logger.info(f"Found {len(reports)} reports for analysis: {analysis_id}")
        return reports

    @staticmethod
    def _generate_summary(analysis: dict) -> str:
        """Generate report summary."""
        return f"Analysis of document {analysis['document_id']}: {analysis['explanation'][:200]}..."

    @staticmethod
    def _format_medical_findings(analysis: dict) -> str:
        """Format medical findings section."""
        entities = analysis.get("medical_entities", [])
        findings = "Medical Findings:\n\n"
        for entity in entities:
            findings += f"- {entity['entity']}: {entity['value']} (confidence: {entity['confidence']:.0%})\n"
        return findings

    @staticmethod
    def _generate_clinical_notes(analysis: dict) -> str:
        """Generate clinical notes section."""
        abnormal_flags = analysis.get("abnormal_flags", [])
        notes = "Clinical Notes:\n\n"
        if abnormal_flags:
            notes += "Abnormal Findings:\n"
            for flag in abnormal_flags:
                notes += f"- {flag['flag']} (Severity: {flag['severity']})\n"
        else:
            notes += "No abnormal findings detected.\n"
        return notes

    @staticmethod
    def _generate_recommendations(analysis: dict) -> str:
        """Generate recommendations section."""
        abnormal_flags = analysis.get("abnormal_flags", [])
        recommendations = "Recommendations:\n\n"
        for flag in abnormal_flags:
            recommendations += f"- {flag['recommendation']}\n"
        recommendations += "\n⚠️ Please consult with a licensed healthcare provider for proper diagnosis and treatment."
        return recommendations
