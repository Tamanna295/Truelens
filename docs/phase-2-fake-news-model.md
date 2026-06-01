# Phase 2 - Fake News Data Pipeline and Model Training

## Objective

Build the first runnable TrueLens model: a transparent NLP baseline that accepts news text, preprocesses it, vectorizes it with TF-IDF, trains a classifier, saves the trained artifact, and supports local command-line inference.

## Files Created or Modified

- `backend/datasets/sample_fake_news.csv`
- `backend/app/services/news_preprocessor.py`
- `backend/app/services/news_inference.py`
- `backend/app/models/news.py`
- `backend/scripts/train_news_model.py`
- `backend/scripts/run_news_inference.py`
- `tests/conftest.py`
- `tests/test_news_preprocessor.py`
- `README.md`

## Architectural Pattern

The preprocessing logic is implemented as a scikit-learn transformer and included inside the serialized pipeline. That prevents training/serving skew because the model uses the same normalization, tokenization, stop-word filtering, and lemmatization at training time and inference time.

The model artifact is stored as one `joblib` file:

```text
backend/ml_models/fake_news_pipeline.joblib
```

Future FastAPI routes will load that artifact through `app.services.news_inference`, keeping API handlers thin and preserving a clean separation between HTTP transport and ML inference.

## Scalability Notes

- Model loading is isolated in `load_news_pipeline`, which lets the future API load the artifact once during application startup instead of reloading it on every request.
- The baseline model is lightweight enough for low-cost deployment on Render or Railway.
- The explicit feature-weight export supports explainability without needing heavyweight LIME or SHAP dependencies in the first MVP.
- The dataset is intentionally small for local verification. A larger Kaggle or curated dataset can later be dropped into the same `text,label` schema without changing the training script.

## Checkpoint

From the repository root:

```powershell
cd C:\Users\TAMANNA M DIGARI\truelens\backend
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts\train_news_model.py
python scripts\run_news_inference.py --text "Anonymous insiders claim a miracle drink cures every disease overnight."
```

Run tests from the repository root:

```powershell
python -m pytest tests
```

The inference command should print a JSON object with:

- `label`
- `confidence`
- `fake_probability`
- `real_probability`
- `suspicious_tokens`
