"""Run image forgery inference from the command line."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.services.image_forgery_inference import DEFAULT_IMAGE_MODEL_PATH  # noqa: E402
from app.services.image_forgery_inference import ImageForgeryDetector  # noqa: E402
from app.services.image_forgery_inference import ImageForgeryModelConfig  # noqa: E402


def parse_args() -> argparse.Namespace:
    """Parse image inference CLI arguments."""

    parser = argparse.ArgumentParser(description="Run TrueLens image inference.")
    parser.add_argument("--image", type=Path, required=True)
    parser.add_argument("--model", type=Path, default=DEFAULT_IMAGE_MODEL_PATH)
    parser.add_argument("--device", type=str, default="cpu")
    parser.add_argument("--image-size", type=int, default=224)
    parser.add_argument("--heatmap-size", type=int, default=32)
    parser.add_argument("--threshold", type=float, default=0.6)
    return parser.parse_args()


def main() -> None:
    """Load the image model and print a structured prediction."""

    args = parse_args()
    detector = ImageForgeryDetector(
        ImageForgeryModelConfig(
            checkpoint_path=args.model,
            image_size=args.image_size,
            device=args.device,
            heatmap_size=args.heatmap_size,
            anomaly_threshold=args.threshold,
        )
    )
    prediction = detector.predict_path(args.image)
    print(json.dumps(prediction.model_dump(), indent=2))


if __name__ == "__main__":
    main()
