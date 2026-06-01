"""Scan history and analytics routes."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.auth.dependencies import get_current_user
from app.models.scan import AnalyticsSummary, ScanSummary
from app.models.user import UserPublic
from app.services.db import get_database
from app.services.scan_history import build_user_analytics, list_user_scans

router = APIRouter(tags=["analytics"])


@router.get("/history", response_model=list[ScanSummary])
async def read_scan_history(
    current_user: Annotated[UserPublic, Depends(get_current_user)],
    database: Annotated[AsyncIOMotorDatabase[Any], Depends(get_database)],
    limit: Annotated[int, Query(ge=1, le=100)] = 25,
) -> list[ScanSummary]:
    """Return recent scans for the authenticated user."""

    return await list_user_scans(database, current_user.id, limit)


@router.get("/analytics/summary", response_model=AnalyticsSummary)
async def read_analytics_summary(
    current_user: Annotated[UserPublic, Depends(get_current_user)],
    database: Annotated[AsyncIOMotorDatabase[Any], Depends(get_database)],
) -> AnalyticsSummary:
    """Return aggregate scan analytics for the authenticated user."""

    return await build_user_analytics(database, current_user.id)
