"""Persistence and aggregation helpers for user scan history."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal

from bson import ObjectId
from bson.errors import InvalidId
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import DESCENDING

from app.models.image import ImageForgeryPrediction
from app.models.news import NewsPrediction
from app.models.scan import AnalyticsSummary, ScanSummary

SCAN_COLLECTION = "scans"


class ScanNotFoundError(ValueError):
    """Raised when a scan does not exist or does not belong to the user."""


def parse_scan_id(scan_id: str) -> ObjectId:
    """Convert a scan id string into a MongoDB ObjectId."""

    try:
        return ObjectId(scan_id)
    except (InvalidId, TypeError) as exc:
        raise ScanNotFoundError("Scan was not found.") from exc


async def save_news_scan(
    database: AsyncIOMotorDatabase[Any],
    user_id: str,
    text: str,
    prediction: NewsPrediction,
) -> dict[str, Any]:
    """Persist one fake-news scan."""

    document = {
        "user_id": user_id,
        "analysis_type": "news",
        "input": {"text": text},
        "prediction": prediction.model_dump(),
        "label": prediction.label,
        "confidence": prediction.confidence,
        "created_at": datetime.now(timezone.utc),
    }
    result = await database[SCAN_COLLECTION].insert_one(document)
    document["_id"] = result.inserted_id
    return document


async def save_image_scan(
    database: AsyncIOMotorDatabase[Any],
    user_id: str,
    filename: str,
    prediction: ImageForgeryPrediction,
) -> dict[str, Any]:
    """Persist one image forgery scan."""

    document = {
        "user_id": user_id,
        "analysis_type": "image",
        "input": {"filename": filename},
        "prediction": prediction.model_dump(),
        "label": prediction.label,
        "confidence": prediction.confidence,
        "created_at": datetime.now(timezone.utc),
    }
    result = await database[SCAN_COLLECTION].insert_one(document)
    document["_id"] = result.inserted_id
    return document


async def get_scan_for_user(
    database: AsyncIOMotorDatabase[Any],
    user_id: str,
    scan_id: str,
) -> dict[str, Any]:
    """Fetch one scan document owned by a user."""

    document = await database[SCAN_COLLECTION].find_one(
        {
            "_id": parse_scan_id(scan_id),
            "user_id": user_id,
        }
    )
    if document is None:
        raise ScanNotFoundError("Scan was not found.")
    return document


async def list_user_scans(
    database: AsyncIOMotorDatabase[Any],
    user_id: str,
    limit: int = 25,
) -> list[ScanSummary]:
    """Return recent scan summaries for one user."""

    cursor = (
        database[SCAN_COLLECTION]
        .find({"user_id": user_id})
        .sort("created_at", DESCENDING)
        .limit(limit)
    )
    return [_to_scan_summary(document) async for document in cursor]


async def build_user_analytics(
    database: AsyncIOMotorDatabase[Any],
    user_id: str,
    recent_limit: int = 10,
) -> AnalyticsSummary:
    """Aggregate scan counts and recent history for one user."""

    documents = [
        document
        async for document in database[SCAN_COLLECTION]
        .find({"user_id": user_id})
        .sort("created_at", DESCENDING)
    ]
    total_scans = len(documents)
    confidences = [float(document.get("confidence", 0.0)) for document in documents]
    average_confidence = (
        round(sum(confidences) / total_scans, 4) if total_scans else 0.0
    )

    return AnalyticsSummary(
        total_scans=total_scans,
        news_scans=_count_by_type(documents, "news"),
        image_scans=_count_by_type(documents, "image"),
        fake_news_count=_count_by_label(documents, "news", "fake"),
        real_news_count=_count_by_label(documents, "news", "real"),
        manipulated_image_count=_count_by_label(
            documents,
            "image",
            "manipulated",
        ),
        authentic_image_count=_count_by_label(documents, "image", "authentic"),
        average_confidence=average_confidence,
        recent_scans=[
            _to_scan_summary(document)
            for document in documents[:recent_limit]
        ],
    )


def _count_by_type(
    documents: list[dict[str, Any]],
    analysis_type: Literal["news", "image"],
) -> int:
    """Count documents by analysis type."""

    return sum(
        1
        for document in documents
        if document["analysis_type"] == analysis_type
    )


def _count_by_label(
    documents: list[dict[str, Any]],
    analysis_type: Literal["news", "image"],
    label: str,
) -> int:
    """Count documents by analysis type and label."""

    return sum(
        1
        for document in documents
        if document["analysis_type"] == analysis_type
        and document.get("label") == label
    )


def _to_scan_summary(document: dict[str, Any]) -> ScanSummary:
    """Convert a scan document into a compact public summary."""

    return ScanSummary(
        id=str(document["_id"]),
        analysis_type=document["analysis_type"],
        label=document["label"],
        confidence=float(document["confidence"]),
        created_at=document["created_at"],
    )
