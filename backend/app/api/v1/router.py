"""API v1 router."""
from fastapi import APIRouter
from app.api.v1.endpoints import health, documents, analysis, reports

router = APIRouter(prefix="/api/v1")

# Include all endpoint routers
router.include_router(health.router)
router.include_router(documents.router)
router.include_router(analysis.router)
router.include_router(reports.router)
