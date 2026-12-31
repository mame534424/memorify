"""Health endpoint.

Answers only when the app can reach Postgres, so it is safe to use as a
readiness probe.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db import get_db

router = APIRouter(tags=["health"])


@router.get("/health")
def health(db: Session = Depends(get_db)) -> dict[str, str]:
    """Return ok, or 503 when the database is unreachable."""
    try:
        db.execute(text("SELECT 1"))
    except Exception as exc:  # pragma: no cover - depends on the environment
        raise HTTPException(status_code=503, detail="database unavailable") from exc

    return {"status": "ok"}
