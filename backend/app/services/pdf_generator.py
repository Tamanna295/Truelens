"""PDF report generation for saved scan results."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table


def generate_scan_pdf(
    scan: dict[str, Any],
    output_dir: Path,
) -> Path:
    """Generate a downloadable PDF report for a scan document."""

    output_dir.mkdir(parents=True, exist_ok=True)
    scan_id = str(scan["_id"])
    output_path = output_dir / f"truelens-report-{scan_id}.pdf"

    styles = getSampleStyleSheet()
    document = SimpleDocTemplate(
        str(output_path),
        pagesize=LETTER,
        title=f"TrueLens Report {scan_id}",
    )
    prediction = scan["prediction"]
    elements: list[Any] = [
        Paragraph("TrueLens Detection Report", styles["Title"]),
        Spacer(1, 16),
        _metadata_table(scan),
        Spacer(1, 16),
        Paragraph("Prediction", styles["Heading2"]),
        _prediction_table(prediction),
    ]

    if scan["analysis_type"] == "news":
        text = escape(_truncate_text(scan["input"]["text"], 1_200))
        elements.extend(
            [
                Spacer(1, 16),
                Paragraph("Analyzed Text", styles["Heading2"]),
                Paragraph(text, styles["BodyText"]),
            ]
        )

    document.build(elements)
    return output_path


def _metadata_table(scan: dict[str, Any]) -> Table:
    """Build the report metadata table."""

    table = Table(
        [
            ["Scan ID", str(scan["_id"])],
            ["Type", scan["analysis_type"]],
            ["Label", scan["label"]],
            ["Confidence", f"{float(scan['confidence']) * 100:.2f}%"],
            ["Created At", scan["created_at"].isoformat()],
        ],
        colWidths=[120, 360],
    )
    table.setStyle(
        [
            ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("PADDING", (0, 0), (-1, -1), 8),
        ]
    )
    return table


def _prediction_table(prediction: dict[str, Any]) -> Table:
    """Build a generic prediction details table."""

    rows = [
        [key.replace("_", " ").title(), _format_value(value)]
        for key, value in prediction.items()
        if key not in {"heatmap_grid", "suspicious_tokens", "anomaly_regions"}
    ]
    table = Table(rows, colWidths=[180, 300])
    table.setStyle(
        [
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("PADDING", (0, 0), (-1, -1), 8),
        ]
    )
    return table


def _format_value(value: Any) -> str:
    """Format primitive prediction values for PDF display."""

    if isinstance(value, float):
        return f"{value:.4f}"
    return str(value)


def _truncate_text(text: str, max_length: int) -> str:
    """Keep report text compact enough for MVP PDF output."""

    if len(text) <= max_length:
        return text
    return f"{text[:max_length]}..."
