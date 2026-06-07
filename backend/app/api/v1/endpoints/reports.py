"""Report generation endpoints."""
from fastapi import APIRouter, HTTPException
from app.schemas.report import ReportResponse, ReportListResponse
from app.services.report_service import ReportService
from app.core.logging import get_logger

logger = get_logger("api.reports")
router = APIRouter(prefix="/reports", tags=["reports"])


@router.post("/{analysis_id}", response_model=ReportResponse, name="Generate Report")
async def generate_report(analysis_id: str):
    """Generate a comprehensive report from analysis results."""
    logger.info(f"Generate report request for analysis: {analysis_id}")

    try:
        report = ReportService.generate_report(analysis_id)

        return ReportResponse(
            report_id=report["report_id"],
            analysis_id=report["analysis_id"],
            document_id=report["document_id"],
            summary=report["summary"],
            medical_findings=report["medical_findings"],
            clinical_notes=report["clinical_notes"],
            recommendations=report["recommendations"],
            created_at=report["created_at"],
        )

    except ValueError as e:
        logger.warning(f"Report generation validation error: {str(e)}")
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Report generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Report generation failed")


@router.get("/{report_id}", response_model=ReportResponse, name="Get Report")
async def get_report(report_id: str):
    """Retrieve a generated report."""
    logger.info(f"Get report: {report_id}")

    report = ReportService.get_report(report_id)
    if not report:
        logger.warning(f"Report not found: {report_id}")
        raise HTTPException(status_code=404, detail="Report not found")

    return ReportResponse(
        report_id=report["report_id"],
        analysis_id=report["analysis_id"],
        document_id=report["document_id"],
        summary=report["summary"],
        medical_findings=report["medical_findings"],
        clinical_notes=report["clinical_notes"],
        recommendations=report["recommendations"],
        created_at=report["created_at"],
    )


@router.get("/analysis/{analysis_id}", response_model=ReportListResponse, name="List Reports by Analysis")
async def list_reports_by_analysis(analysis_id: str):
    """Get all reports for an analysis."""
    logger.info(f"List reports for analysis: {analysis_id}")

    reports = ReportService.get_reports_by_analysis(analysis_id)
    report_responses = [
        ReportResponse(
            report_id=report["report_id"],
            analysis_id=report["analysis_id"],
            document_id=report["document_id"],
            summary=report["summary"],
            medical_findings=report["medical_findings"],
            clinical_notes=report["clinical_notes"],
            recommendations=report["recommendations"],
            created_at=report["created_at"],
        )
        for report in reports
    ]

    return ReportListResponse(
        reports=report_responses,
        total=len(report_responses),
    )
