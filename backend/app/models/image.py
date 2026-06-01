"""Domain models for image forgery detection outputs."""

from __future__ import annotations

from pydantic import BaseModel, Field


class AnomalyRegion(BaseModel):
    """A localized image area that contributed to manipulation evidence."""

    x: int = Field(..., ge=0)
    y: int = Field(..., ge=0)
    width: int = Field(..., ge=1)
    height: int = Field(..., ge=1)
    score: float = Field(..., ge=0.0, le=1.0)


class ImageForgeryPrediction(BaseModel):
    """Structured prediction returned by the image forgery service."""

    label: str = Field(..., pattern="^(authentic|manipulated)$")
    confidence: float = Field(..., ge=0.0, le=1.0)
    forgery_probability: float = Field(..., ge=0.0, le=1.0)
    authenticity_probability: float = Field(..., ge=0.0, le=1.0)
    image_width: int = Field(..., ge=1)
    image_height: int = Field(..., ge=1)
    heatmap_grid: list[list[float]]
    anomaly_regions: list[AnomalyRegion]
