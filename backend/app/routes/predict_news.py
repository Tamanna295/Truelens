"""Fake-news prediction routes."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.auth.dependencies import get_current_user
from app.models.scan import NewsAnalysisRequest, NewsAnalysisResponse
from app.models.user import UserPublic
from app.services.db import get_database
from app.services.news_inference import (
    FakeNewsModelNotFoundError,
    predict_news_text,
)
from app.services.scan_history import save_news_scan

router = APIRouter(prefix="/news", tags=["predictions"])


@router.post("/analyze", response_model=NewsAnalysisResponse)
async def analyze_news_text(
    payload: NewsAnalysisRequest,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
    database: Annotated[AsyncIOMotorDatabase[Any], Depends(get_database)],
) -> NewsAnalysisResponse:
    """Analyze text for fake-news likelihood and save the scan."""

    try:
        prediction = predict_news_text(payload.text)
    except FakeNewsModelNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    scan = await save_news_scan(
        database=database,
        user_id=current_user.id,
        text=payload.text,
        prediction=prediction,
    )
    return NewsAnalysisResponse(
        scan_id=str(scan["_id"]),
        analysis_type="news",
        created_at=scan["created_at"],
        prediction=prediction,
    )
