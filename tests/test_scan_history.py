from datetime import datetime, timezone

import pytest
from bson import ObjectId

from app.services.scan_history import (
    ScanNotFoundError,
    _to_scan_summary,
    parse_scan_id,
)


def test_parse_scan_id_returns_object_id() -> None:
    scan_id = str(ObjectId())

    assert isinstance(parse_scan_id(scan_id), ObjectId)


def test_parse_scan_id_rejects_invalid_id() -> None:
    with pytest.raises(ScanNotFoundError):
        parse_scan_id("not-a-valid-object-id")


def test_to_scan_summary_serializes_scan_document() -> None:
    scan_id = ObjectId()
    document = {
        "_id": scan_id,
        "analysis_type": "news",
        "label": "fake",
        "confidence": 0.91,
        "created_at": datetime.now(timezone.utc),
    }

    summary = _to_scan_summary(document)

    assert summary.id == str(scan_id)
    assert summary.analysis_type == "news"
    assert summary.label == "fake"
