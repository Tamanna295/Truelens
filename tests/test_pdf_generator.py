from datetime import datetime, timezone
from pathlib import Path

from bson import ObjectId

from app.services.pdf_generator import generate_scan_pdf


def test_generate_scan_pdf_creates_file(tmp_path: Path) -> None:
    scan = {
        "_id": ObjectId(),
        "analysis_type": "news",
        "input": {"text": "A short analyzed article body for report output."},
        "prediction": {
            "label": "fake",
            "confidence": 0.91,
            "fake_probability": 0.91,
            "real_probability": 0.09,
            "suspicious_tokens": [],
        },
        "label": "fake",
        "confidence": 0.91,
        "created_at": datetime.now(timezone.utc),
    }

    output_path = generate_scan_pdf(scan, tmp_path)

    assert output_path.exists()
    assert output_path.suffix == ".pdf"
    assert output_path.stat().st_size > 0
