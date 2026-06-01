"""PDF report download routes."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.auth.dependencies import get_current_user
from app.core.config import Settings, get_settings
from app.models.user import UserPublic
from app.services.db import get_database
from app.services.pdf_generator import generate_scan_pdf
from app.services.scan_history import ScanNotFoundError, get_scan_for_user

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/{scan_id}")
async def download_scan_report(
    scan_id: str,
    current_user: Annotated[UserPublic, Depends(get_current_user)],
    database: Annotated[AsyncIOMotorDatabase[Any], Depends(get_database)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> FileResponse:
    """Generate and download a PDF report for one scan."""

    try:
        scan = await get_scan_for_user(database, current_user.id, scan_id)
    except ScanNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    output_path = generate_scan_pdf(scan, Path(settings.report_output_dir))
    return FileResponse(
        output_path,
        media_type="application/pdf",
        filename=output_path.name,
    )
