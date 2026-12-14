from datetime import datetime, timezone

from fastapi import APIRouter

from app.core.config import settings

router = APIRouter(tags=["Health"])


@router.get("/health", summary="API v1 Health Check")
async def health_check() -> dict[str, str]:
    """Return service health status and metadata."""
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "version": settings.PROJECT_VERSION,
        "environment": settings.ENVIRONMENT,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@router.get("/ready", summary="API v1 Readiness Check")
async def readiness_check() -> dict[str, str]:
    """Verify database connectivity."""
    from sqlalchemy import text
    from app.database.database import AsyncSessionLocal

    async with AsyncSessionLocal() as db:
        await db.execute(text("SELECT 1"))
    return {"status": "ready"}
