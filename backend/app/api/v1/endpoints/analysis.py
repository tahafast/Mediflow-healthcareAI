"""Document analysis endpoints with integrated DocumentAgent."""
from fastapi import APIRouter, HTTPException
from app.schemas.analysis import AnalysisRequest, AnalysisResponse, MedicalEntity, AbnormalFlag
from app.services.analysis_service import AnalysisService
from app.services.safety_service import SafetyService
from app.core.logging import get_logger

logger = get_logger("api.analysis")
router = APIRouter(prefix="/analysis", tags=["analysis"])

# Initialize analysis service with DocumentAgent
analysis_service = AnalysisService()


@router.post("/{document_id}", response_model=AnalysisResponse, name="Analyze Document")
async def analyze_document(document_id: str):
    """
    Analyze a medical document using integrated DocumentAgent pipeline.

    Pipeline:
    1. Extract OCR text
    2. DocumentAgent understands document type, sections, specialties
    3. Extract medical entities
    4. Generate explanation
    5. Identify abnormal findings
    6. Validate with SafetyService
    7. Return structured response

    Args:
        document_id: Document to analyze

    Returns:
        Complete analysis with document understanding, entities, explanation

    Raises:
        HTTPException: 404 if document not found, 500 if analysis fails
    """
    logger.info(f"=== Analyze document endpoint called: {document_id} ===")

    try:
        # Perform full analysis using service
        analysis = await analysis_service.analyze_document(document_id)

        logger.debug(f"Analysis service returned: {list(analysis.keys())}")

        # Format response
        medical_specialties = [
            spec for spec in analysis.get("medical_specialties", [])
        ]

        test_categories = [
            cat for cat in analysis.get("test_categories", [])
        ]

        # Build entity responses
        medical_entities = [
            MedicalEntity(
                entity=e.get("entity", "Unknown"),
                value=e.get("value", ""),
                confidence=e.get("confidence", 0.5),
            )
            for e in analysis.get("medical_entities", [])
        ]

        # Build abnormal flags
        abnormal_flags = [
            AbnormalFlag(
                flag=f.get("flag", "Unknown"),
                severity=f.get("severity", "low"),
                recommendation=f.get("recommendation", "Monitor"),
            )
            for f in analysis.get("abnormal_flags", [])
        ]

        # Build response
        response = AnalysisResponse(
            analysis_id=analysis["analysis_id"],
            document_id=analysis["document_id"],
            document_type=analysis.get("document_type", "Unknown"),
            medical_specialties=medical_specialties,
            test_categories=test_categories,
            extracted_text=analysis["extracted_text"],
            medical_entities=medical_entities,
            abnormal_flags=abnormal_flags,
            explanation=analysis["explanation"],
            safety_notice=analysis.get(
                "safety_notice",
                SafetyService.SAFETY_DISCLAIMER,
            ),
            created_at=analysis["created_at"],
        )

        logger.info(f"Analysis response prepared: {response.analysis_id}")
        return response

    except ValueError as e:
        logger.warning(f"Analysis validation error: {str(e)}")
        raise HTTPException(status_code=404, detail=str(e))

    except Exception as e:
        logger.error(f"Analysis endpoint error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Document analysis failed")


@router.get("/{analysis_id}", name="Get Analysis")
async def get_analysis(analysis_id: str):
    """
    Retrieve previously completed analysis results.

    Args:
        analysis_id: Analysis record ID

    Returns:
        Complete analysis results

    Raises:
        HTTPException: 404 if analysis not found
    """
    logger.info(f"Get analysis: {analysis_id}")

    analysis = AnalysisService.get_analysis(analysis_id)
    if not analysis:
        logger.warning(f"Analysis not found: {analysis_id}")
        raise HTTPException(status_code=404, detail="Analysis not found")

    # Format response
    medical_specialties = [
        spec for spec in analysis.get("medical_specialties", [])
    ]

    test_categories = [
        cat for cat in analysis.get("test_categories", [])
    ]

    medical_entities = [
        MedicalEntity(
            entity=e.get("entity", "Unknown"),
            value=e.get("value", ""),
            confidence=e.get("confidence", 0.5),
        )
        for e in analysis.get("medical_entities", [])
    ]

    abnormal_flags = [
        AbnormalFlag(
            flag=f.get("flag", "Unknown"),
            severity=f.get("severity", "low"),
            recommendation=f.get("recommendation", "Monitor"),
        )
        for f in analysis.get("abnormal_flags", [])
    ]

    return AnalysisResponse(
        analysis_id=analysis["analysis_id"],
        document_id=analysis["document_id"],
        document_type=analysis.get("document_type", "Unknown"),
        medical_specialties=medical_specialties,
        test_categories=test_categories,
        extracted_text=analysis["extracted_text"],
        medical_entities=medical_entities,
        abnormal_flags=abnormal_flags,
        explanation=analysis["explanation"],
        safety_notice=analysis.get("safety_notice", SafetyService.SAFETY_DISCLAIMER),
        created_at=analysis["created_at"],
    )
