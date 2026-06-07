"""Response utilities for consistent API responses."""
from typing import Any, Optional
from pydantic import BaseModel


class APIResponse(BaseModel):
    """Standard API response wrapper."""

    success: bool
    message: str
    data: Optional[Any] = None
    error: Optional[str] = None


def success_response(
    message: str, data: Optional[Any] = None, status_code: int = 200
) -> dict:
    """Create a success response."""
    return {
        "success": True,
        "message": message,
        "data": data,
        "error": None,
    }


def error_response(
    message: str, error: str, status_code: int = 400
) -> dict:
    """Create an error response."""
    return {
        "success": False,
        "message": message,
        "data": None,
        "error": error,
    }
