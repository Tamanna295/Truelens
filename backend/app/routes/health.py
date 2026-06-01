"""Health and readiness routes."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.config import Settings, get_settings
from app.services.db import ping_database

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check(
    settings: Annotated[Settings, Depends(get_settings)],
) -> dict[str, str]:
    """Return application status without failing when MongoDB is unavailable."""

    database_status = "connected" if await ping_database() else "unavailable"
    return {
        "status": "ok",
        "service": settings.app_name,
        "environment": settings.app_env,
        "database": database_status,
    }


@router.get("/ready")
async def readiness_check(
    settings: Annotated[Settings, Depends(get_settings)],
) -> dict[str, str]:
    """Return success only when dependencies required for traffic are available."""

    if not await ping_database():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is unavailable.",
        )

    return {
        "status": "ready",
        "service": settings.app_name,
        "database": "connected",
    }
