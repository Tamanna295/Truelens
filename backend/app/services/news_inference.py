"""Inference helpers for the fake-news model artifact."""

from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
from sklearn.pipeline import Pipeline

from app.models.news import NewsPrediction, SuspiciousToken
from app.services.news_preprocessor import tokenize

DEFAULT_MODEL_PATH = Path(__file__).resolve().parents[2] / "ml_models" / (
    "fake_news_pipeline.joblib"
)


class FakeNewsModelNotFoundError(FileNotFoundError):
    """Raised when the trained fake-news artifact has not been created yet."""


def load_news_pipeline(model_path: Path = DEFAULT_MODEL_PATH) -> Pipeline:
    """Load the serialized fake-news pipeline from disk."""

    if not model_path.exists():
        raise FakeNewsModelNotFoundError(
            f"Model artifact was not found at {model_path}. "
            "Run `python scripts/train_news_model.py` from the backend folder."
        )

    pipeline = joblib.load(model_path)
    if not isinstance(pipeline, Pipeline):
        raise TypeError(f"Expected a scikit-learn Pipeline, got {type(pipeline)!r}.")
    return pipeline


def predict_news_text(
    text: str,
    pipeline: Pipeline | None = None,
    top_k: int = 8,
) -> NewsPrediction:
    """Predict whether one text sample is fake or real."""

    if not text.strip():
        raise ValueError("Text must contain at least one non-whitespace character.")

    active_pipeline = pipeline or load_news_pipeline()
    probabilities = active_pipeline.predict_proba([text])[0]
    class_labels = list(active_pipeline.classes_)
    fake_index = class_labels.index("fake")
    real_index = class_labels.index("real")

    fake_probability = float(probabilities[fake_index])
    real_probability = float(probabilities[real_index])
    label = "fake" if fake_probability >= real_probability else "real"
    confidence = max(fake_probability, real_probability)

    return NewsPrediction(
        label=label,
        confidence=round(confidence, 4),
        fake_probability=round(fake_probability, 4),
        real_probability=round(real_probability, 4),
        suspicious_tokens=_extract_suspicious_tokens(text, active_pipeline, top_k),
    )


def _extract_suspicious_tokens(
    text: str,
    pipeline: Pipeline,
    top_k: int,
) -> list[SuspiciousToken]:
    """Return input tokens with the strongest learned fake-class weights."""

    vectorizer = pipeline.named_steps["tfidf"]
    classifier = pipeline.named_steps["classifier"]
    feature_names = vectorizer.get_feature_names_out()
    fake_class_index = list(classifier.classes_).index("fake")

    if classifier.coef_.shape[0] == 1:
        learned_positive_class = classifier.classes_[1]
        learned_weights = classifier.coef_[0]
        fake_weights = (
            learned_weights if learned_positive_class == "fake" else -learned_weights
        )
    else:
        fake_weights = classifier.coef_[fake_class_index]

    token_set = set(tokenize(text))
    scored_tokens: list[tuple[str, float]] = []

    for token in token_set:
        feature_index = np.where(feature_names == token)[0]
        if feature_index.size == 0:
            continue
        weight = float(fake_weights[int(feature_index[0])])
        if weight > 0:
            scored_tokens.append((token, weight))

    scored_tokens.sort(key=lambda item: item[1], reverse=True)
    return [
        SuspiciousToken(token=token, weight=round(weight, 4))
        for token, weight in scored_tokens[:top_k]
    ]
