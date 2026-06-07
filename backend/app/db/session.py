"""Database session management."""
from sqlalchemy.orm import Session
from app.db.base import SessionLocal


def get_session() -> Session:
    """Get a new database session."""
    return SessionLocal()
