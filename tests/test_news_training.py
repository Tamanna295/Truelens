from pathlib import Path

from app.services.news_inference import predict_news_text
from scripts.train_news_model import build_pipeline, load_dataset

DATASET_PATH = Path(__file__).resolve().parents[1] / (
    "backend/datasets/sample_fake_news.csv"
)


def test_training_pipeline_can_predict_sample_dataset() -> None:
    data = load_dataset(DATASET_PATH)
    pipeline = build_pipeline()
    pipeline.fit(data["text"], data["label"])

    prediction = predict_news_text(
        "Anonymous insiders claim a miracle cure works overnight.",
        pipeline=pipeline,
    )

    assert prediction.label in {"fake", "real"}
    assert 0.0 <= prediction.confidence <= 1.0
    probability_sum = prediction.fake_probability + prediction.real_probability

    assert abs(probability_sum - 1.0) < 0.01
