"""Run fake-news inference from the command line."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.services.news_inference import DEFAULT_MODEL_PATH  # noqa: E402
from app.services.news_inference import load_news_pipeline  # noqa: E402
from app.services.news_inference import predict_news_text  # noqa: E402


def parse_args() -> argparse.Namespace:
    """Parse inference CLI arguments."""

    parser = argparse.ArgumentParser(description="Run TrueLens news inference.")
    parser.add_argument("--text", type=str, required=True)
    parser.add_argument("--model", type=Path, default=DEFAULT_MODEL_PATH)
    parser.add_argument("--top-k", type=int, default=8)
    return parser.parse_args()


def main() -> None:
    """Load the saved pipeline and print a structured prediction."""

    args = parse_args()
    pipeline = load_news_pipeline(args.model)
    prediction = predict_news_text(args.text, pipeline=pipeline, top_k=args.top_k)
    print(json.dumps(prediction.model_dump(), indent=2))


if __name__ == "__main__":
    main()
