"""Pydantic schemas for scan history, analytics, and reports."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.models.image import ImageForgeryPrediction
from app.models.news import NewsPrediction


class NewsAnalysisRequest(BaseModel):
    """Request body for fake-news text analysis."""

    text: str = Field(..., min_length=20, max_length=20_000)


class NewsAnalysisResponse(BaseModel):
    """Response body for fake-news text analysis."""

    scan_id: str
    analysis_type: Literal["news"]
    created_at: datetime
    prediction: NewsPrediction


class ImageAnalysisResponse(BaseModel):
    """Response body for image forgery analysis."""

    scan_id: str
    analysis_type: Literal["image"]
    filename: str
    created_at: datetime
    prediction: ImageForgeryPrediction


class ScanSummary(BaseModel):
    """Compact scan record used by history and analytics views."""

    id: str
    analysis_type: Literal["news", "image"]
    label: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    created_at: datetime


class AnalyticsSummary(BaseModel):
    """Aggregated trust analytics for one authenticated user."""

    total_scans: int
    news_scans: int
    image_scans: int
    fake_news_count: int
    real_news_count: int
    manipulated_image_count: int
    authentic_image_count: int
    average_confidence: float = Field(..., ge=0.0, le=1.0)
    recent_scans: list[ScanSummary]
