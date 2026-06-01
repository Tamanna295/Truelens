"""Train the Phase 2 fake-news baseline model."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import joblib  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.feature_extraction.text import TfidfVectorizer  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import accuracy_score  # noqa: E402
from sklearn.metrics import classification_report, f1_score  # noqa: E402
from sklearn.model_selection import train_test_split  # noqa: E402
from sklearn.pipeline import Pipeline  # noqa: E402

from app.services.news_preprocessor import NewsTextPreprocessor  # noqa: E402

DEFAULT_DATASET_PATH = PROJECT_ROOT / "datasets" / "sample_fake_news.csv"
DEFAULT_MODEL_PATH = PROJECT_ROOT / "ml_models" / "fake_news_pipeline.joblib"
DEFAULT_METRICS_PATH = PROJECT_ROOT / "ml_models" / "fake_news_metrics.json"
DEFAULT_FEATURES_PATH = PROJECT_ROOT / "ml_models" / "fake_news_feature_weights.json"


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments for reproducible training."""

    parser = argparse.ArgumentParser(description="Train the TrueLens news model.")
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET_PATH)
    parser.add_argument("--model-output", type=Path, default=DEFAULT_MODEL_PATH)
    parser.add_argument("--metrics-output", type=Path, default=DEFAULT_METRICS_PATH)
    parser.add_argument("--features-output", type=Path, default=DEFAULT_FEATURES_PATH)
    parser.add_argument("--test-size", type=float, default=0.25)
    parser.add_argument("--random-state", type=int, default=42)
    return parser.parse_args()


def load_dataset(dataset_path: Path) -> pd.DataFrame:
    """Load and validate the training dataset."""

    if not dataset_path.exists():
        raise FileNotFoundError(f"Dataset not found: {dataset_path}")

    data = pd.read_csv(dataset_path)
    required_columns = {"text", "label"}
    missing_columns = required_columns.difference(data.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"Dataset is missing required columns: {missing}")

    data = data[["text", "label"]].dropna()
    data["text"] = data["text"].astype(str).str.strip()
    data["label"] = data["label"].astype(str).str.lower().str.strip()
    data = data[data["text"].str.len() > 0]
    data = data[data["label"].isin({"fake", "real"})]

    if data["label"].nunique() != 2:
        raise ValueError("Dataset must contain both 'fake' and 'real' labels.")
    if len(data) < 20:
        raise ValueError("Dataset must contain at least 20 valid rows.")

    return data.reset_index(drop=True)


def build_pipeline() -> Pipeline:
    """Build a transparent NLP baseline pipeline."""

    return Pipeline(
        steps=[
            ("preprocess", NewsTextPreprocessor()),
            (
                "tfidf",
                TfidfVectorizer(
                    ngram_range=(1, 2),
                    min_df=1,
                    max_df=0.95,
                    sublinear_tf=True,
                ),
            ),
            (
                "classifier",
                LogisticRegression(
                    class_weight="balanced",
                    max_iter=1_000,
                    random_state=42,
                    solver="liblinear",
                ),
            ),
        ]
    )


def train_model(
    data: pd.DataFrame,
    test_size: float,
    random_state: int,
) -> tuple[Pipeline, dict[str, object]]:
    """Train the model and return evaluation metrics."""

    x_train, x_test, y_train, y_test = train_test_split(
        data["text"],
        data["label"],
        test_size=test_size,
        random_state=random_state,
        stratify=data["label"],
    )

    pipeline = build_pipeline()
    pipeline.fit(x_train, y_train)
    predictions = pipeline.predict(x_test)

    metrics: dict[str, object] = {
        "accuracy": round(float(accuracy_score(y_test, predictions)), 4),
        "macro_f1": round(float(f1_score(y_test, predictions, average="macro")), 4),
        "train_rows": int(len(x_train)),
        "test_rows": int(len(x_test)),
        "class_distribution": data["label"].value_counts().to_dict(),
        "classification_report": classification_report(
            y_test,
            predictions,
            output_dict=True,
            zero_division=0,
        ),
    }
    return pipeline, metrics


def extract_feature_weights(pipeline: Pipeline, top_n: int = 25) -> dict[str, object]:
    """Extract top real/fake weighted TF-IDF features for model explainability."""

    vectorizer = pipeline.named_steps["tfidf"]
    classifier = pipeline.named_steps["classifier"]
    feature_names = vectorizer.get_feature_names_out()
    learned_weights = classifier.coef_[0]
    learned_positive_class = classifier.classes_[1]
    fake_weights = (
        learned_weights if learned_positive_class == "fake" else -learned_weights
    )

    top_fake_indices = fake_weights.argsort()[-top_n:][::-1]
    top_real_indices = fake_weights.argsort()[:top_n]

    return {
        "top_fake_features": [
            {
                "feature": feature_names[index],
                "weight": round(float(fake_weights[index]), 4),
            }
            for index in top_fake_indices
        ],
        "top_real_features": [
            {
                "feature": feature_names[index],
                "weight": round(float(fake_weights[index]), 4),
            }
            for index in top_real_indices
        ],
    }


def write_json(path: Path, payload: dict[str, object]) -> None:
    """Write formatted JSON to disk."""

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def main() -> None:
    """Train, evaluate, and persist the fake-news baseline."""

    args = parse_args()
    data = load_dataset(args.dataset)
    pipeline, metrics = train_model(data, args.test_size, args.random_state)

    args.model_output.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, args.model_output)
    write_json(args.metrics_output, metrics)
    write_json(args.features_output, extract_feature_weights(pipeline))

    print(f"Model saved to: {args.model_output}")
    print(f"Metrics saved to: {args.metrics_output}")
    print(f"Feature weights saved to: {args.features_output}")
    print(f"Accuracy: {metrics['accuracy']} | Macro F1: {metrics['macro_f1']}")


if __name__ == "__main__":
    main()
