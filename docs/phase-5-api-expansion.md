# Phase 5 - Prediction APIs, Analytics, and PDF Reports

## Objective

Expose the model and analytics capabilities through protected REST endpoints.
This phase turns the backend services from earlier phases into API contracts the
future React frontend can consume.

## Files Created or Modified

- `backend/app/models/scan.py`
- `backend/app/routes/predict_news.py`
- `backend/app/routes/predict_image.py`
- `backend/app/routes/analytics.py`
- `backend/app/routes/reports.py`
- `backend/app/services/scan_history.py`
- `backend/app/services/pdf_generator.py`
- `backend/app/services/db.py`
- `backend/app/services/image_forgery_inference.py`
- `backend/main.py`
- `tests/test_scan_history.py`
- `tests/test_pdf_generator.py`
- `tests/test_app.py`

## API Endpoints

All Phase 5 endpoints require authentication.

```text
POST /api/v1/news/analyze
POST /api/v1/images/analyze
GET  /api/v1/history
GET  /api/v1/analytics/summary
GET  /api/v1/reports/{scan_id}
```

The root endpoint is also available for quick browser checks:

```text
GET /
```

## Required Secrets and Artifacts

No new external API key is required.

Required for auth and history:

```env
MONGODB_URI=<your MongoDB Atlas URI>
JWT_SECRET_KEY=<your local JWT signing secret>
```

Required for news prediction:

```text
backend/ml_models/fake_news_pipeline.joblib
```

Generate it with:

```powershell
cd "C:\Users\TAMANNA M DIGARI\truelens\backend"
.\.venv\Scripts\python.exe scripts\train_news_model.py
```

Required for image prediction:

```text
backend/ml_models/image_forgery_efficientnet_b0.pt
```

The image endpoint returns `503` until that checkpoint is available.

## Manual API Checkpoint

Start the backend:

```powershell
cd "C:\Users\TAMANNA M DIGARI\truelens\backend"
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Register a user:

```powershell
$register = Invoke-RestMethod `
  -Method Post `
  -Uri "http://127.0.0.1:8000/api/v1/auth/register" `
  -ContentType "application/json" `
  -Body '{"email":"demo@truelens.dev","password":"SecurePass123","full_name":"Demo User"}'
```

Login:

```powershell
$login = Invoke-RestMethod `
  -Method Post `
  -Uri "http://127.0.0.1:8000/api/v1/auth/login" `
  -ContentType "application/json" `
  -Body '{"email":"demo@truelens.dev","password":"SecurePass123"}'

$token = $login.access_token
```

Analyze news:

```powershell
$news = Invoke-RestMethod `
  -Method Post `
  -Uri "http://127.0.0.1:8000/api/v1/news/analyze" `
  -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" `
  -Body '{"text":"Anonymous insiders claim a miracle drink cures every disease overnight."}'

$news
```

Fetch analytics:

```powershell
Invoke-RestMethod `
  -Method Get `
  -Uri "http://127.0.0.1:8000/api/v1/analytics/summary" `
  -Headers @{ Authorization = "Bearer $token" }
```

Download a PDF report:

```powershell
Invoke-WebRequest `
  -Uri "http://127.0.0.1:8000/api/v1/reports/$($news.scan_id)" `
  -Headers @{ Authorization = "Bearer $token" } `
  -OutFile "truelens-report.pdf"
```

## Phase Validation

```powershell
cd "C:\Users\TAMANNA M DIGARI\truelens\backend"
.\.venv\Scripts\python.exe -m pytest ..\tests
.\.venv\Scripts\python.exe -m ruff check .
```
