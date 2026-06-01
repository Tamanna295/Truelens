"""Validate that an image forgery checkpoint matches the service model."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.services.image_forgery_inference import DEFAULT_IMAGE_MODEL_PATH  # noqa: E402
from app.services.image_forgery_inference import ImageForgeryDetector  # noqa: E402
from app.services.image_forgery_inference import ImageForgeryModelConfig  # noqa: E402


def parse_args() -> argparse.Namespace:
    """Parse checkpoint validation arguments."""

    parser = argparse.ArgumentParser(
        description="Validate the TrueLens image checkpoint."
    )
    parser.add_argument("--model", type=Path, default=DEFAULT_IMAGE_MODEL_PATH)
    parser.add_argument("--device", type=str, default="cpu")
    return parser.parse_args()


def main() -> None:
    """Load the checkpoint and print a success message."""

    args = parse_args()
    ImageForgeryDetector(
        ImageForgeryModelConfig(
            checkpoint_path=args.model,
            device=args.device,
        )
    )
    print(f"Checkpoint is compatible: {args.model}")


if __name__ == "__main__":
    main()
