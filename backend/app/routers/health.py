from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import get_db

router = APIRouter(tags=["Health"])


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    """Verify API and database connectivity."""
    settings = get_settings()
    db_status = "up"
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_status = "down"

    return {
        "status": "UP" if db_status == "up" else "DEGRADED",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "database": db_status,
    }
