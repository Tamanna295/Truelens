"""Domain models for fake-news model outputs."""

from __future__ import annotations

from pydantic import BaseModel, Field


class SuspiciousToken(BaseModel):
    """A token that strongly influenced a fake-news prediction."""

    token: str = Field(..., min_length=1)
    weight: float


class NewsPrediction(BaseModel):
    """Structured output returned by the fake-news inference service."""

    label: str = Field(..., pattern="^(fake|real)$")
    confidence: float = Field(..., ge=0.0, le=1.0)
    fake_probability: float = Field(..., ge=0.0, le=1.0)
    real_probability: float = Field(..., ge=0.0, le=1.0)
    suspicious_tokens: list[SuspiciousToken]
