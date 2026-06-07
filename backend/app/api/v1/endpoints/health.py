"""Health check endpoint."""
from fastapi import APIRouter
from app.core.config import get_settings

router = APIRouter(tags=["health"])
settings = get_settings()


@router.get("/health", name="Health Check")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


@router.get("/ready", name="Readiness Check")
async def readiness_check():
    """Readiness check endpoint."""
    return {
        "status": "ready",
        "app": settings.APP_NAME,
    }
