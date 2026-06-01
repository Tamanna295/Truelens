"""Image forgery prediction routes."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.auth.dependencies import get_current_user
from app.models.scan import ImageAnalysisResponse
from app.models.user import UserPublic
from app.services.db import get_database
from app.services.image_forgery_inference import (
    ImageForgeryModelNotFoundError,
    get_image_forgery_detector,
)
from app.services.image_preprocessor import (
    ImageValidationError,
    load_image_from_bytes,
)
from app.services.scan_history import save_image_scan

router = APIRouter(prefix="/images", tags=["predictions"])


@router.post("/analyze", response_model=ImageAnalysisResponse)
async def analyze_image(
    current_user: Annotated[UserPublic, Depends(get_current_user)],
    database: Annotated[AsyncIOMotorDatabase[Any], Depends(get_database)],
    file: Annotated[UploadFile, File(...)],
) -> ImageAnalysisResponse:
    """Analyze an uploaded image for manipulation likelihood."""

    image_bytes = await file.read()
    filename = file.filename or "uploaded-image"

    try:
        image = load_image_from_bytes(image_bytes, filename)
        prediction = get_image_forgery_detector().predict_image(image)
    except ImageValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc
    except ImageForgeryModelNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    scan = await save_image_scan(
        database=database,
        user_id=current_user.id,
        filename=filename,
        prediction=prediction,
    )
    return ImageAnalysisResponse(
        scan_id=str(scan["_id"]),
        analysis_type="image",
        filename=filename,
        created_at=scan["created_at"],
        prediction=prediction,
    )
