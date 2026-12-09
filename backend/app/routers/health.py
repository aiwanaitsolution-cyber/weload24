from fastapi import APIRouter
from sqlalchemy import text

from app.db import SessionLocal

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict[str, str]:
    try:
        with SessionLocal() as db:
            db.execute(text("SELECT 1"))
        return {"status": "ok", "service": "weload24-api", "database": "ok"}
    except Exception:
        return {"status": "degraded", "service": "weload24-api", "database": "unavailable"}
