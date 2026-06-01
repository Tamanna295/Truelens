# TrueLens

TrueLens is an AI-powered Fake News and Deepfake Detection Platform built as a production-style full-stack portfolio project. The system is organized as a decoupled monorepo with a stateless FastAPI backend, a modular React frontend, ML inference services, MongoDB-backed history, JWT authentication, credibility analysis, analytics, and PDF report generation.

The current frontend is an MVP version focused on system architecture, data flow, and model stability. Future iterations will introduce advanced UI/UX layouts, real-time animations, and a futuristic visual aesthetic.

## Phase 1 Objective

Set up the monorepo infrastructure without implementing application features yet. This phase establishes the project boundaries, dependency manifests, environment configuration, and folder layout needed for future backend, ML, and frontend work.

## Architecture Strategy

- `backend/` is a stateless REST API boundary. It will expose FastAPI routes for auth, predictions, credibility, analytics, and reports.
- `frontend/` is a Vite React MVP shell. It will call the backend only through service modules so the UI can be redesigned later without changing backend or ML code.
- `backend/ml_models/` is reserved for serialized model artifacts and inference modules. Heavy model loading will be centralized later to avoid per-request reloads.
- Secrets are never committed. Runtime values are loaded from `.env` files based on the provided examples.

## Terminal Initialization Commands

Run these from the repository root:

```powershell
# 1. Create the backend virtual environment
cd backend
python -m venv .venv

# 2. Activate the virtual environment
.\.venv\Scripts\Activate.ps1

# 3. Upgrade packaging tools
python -m pip install --upgrade pip setuptools wheel

# 4. Install backend and ML dependencies
pip install -r requirements.txt

# 5. Return to the repo root and install frontend dependencies
cd ..\frontend
npm install
```

On macOS or Linux, activate Python with:

```bash
source backend/.venv/bin/activate
```

## Phase 1 Verification

```powershell
# Backend dependency check
cd backend
.\.venv\Scripts\Activate.ps1
python -m pip check

# Frontend dependency check
cd ..\frontend
npm install
npm run lint
```

The frontend lint command is wired in `package.json`; source files will be added in a later phase.

## Phase 2 - Fake News NLP Baseline

Phase 2 adds a runnable TF-IDF and logistic-regression fake-news classifier. The baseline is intentionally transparent: it serializes preprocessing, vectorization, and classification as one scikit-learn pipeline, then exports metrics and top weighted features for explainability.

Train the model from the `backend` directory:

```powershell
cd C:\Users\TAMANNA M DIGARI\truelens\backend
.\.venv\Scripts\Activate.ps1
python scripts\train_news_model.py
```

Run inference after training:

```powershell
python scripts\run_news_inference.py --text "Anonymous insiders claim a miracle drink cures every disease overnight."
```

Expected generated artifacts:

- `backend/ml_models/fake_news_pipeline.joblib`
- `backend/ml_models/fake_news_metrics.json`
- `backend/ml_models/fake_news_feature_weights.json`

## Phase 3 - Image Forgery Inference Baseline

Phase 3 adds the computer-vision inference layer for manipulated-image and
deepfake-style forgery detection. It uses an EfficientNet-B0 transfer-learning
architecture, loads a fine-tuned PyTorch checkpoint, returns forgery
probability, and produces Grad-CAM anomaly coordinates for future heatmap UI.

Expected checkpoint location:

```text
backend/ml_models/image_forgery_efficientnet_b0.pt
```

Run image inference:

```powershell
cd C:\Users\TAMANNA M DIGARI\truelens\backend
.\.venv\Scripts\Activate.ps1
python scripts\run_image_inference.py --image path\to\sample.jpg
```

Use a custom checkpoint:

```powershell
python scripts\run_image_inference.py `
  --image path\to\sample.jpg `
  --model path\to\image_forgery_efficientnet_b0.pt
```

Validate checkpoint compatibility:

```powershell
python scripts\validate_image_checkpoint.py
```

## Phase 4 - FastAPI Backend Core and JWT Auth

Phase 4 adds the FastAPI backend entrypoint, environment-based settings,
MongoDB lifecycle management, password hashing, JWT utilities, auth routes, and
protected-route dependencies.

Run the backend API:

```powershell
cd "C:\Users\TAMANNA M DIGARI\truelens\backend"
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Open:

```text
http://127.0.0.1:8000/docs
http://127.0.0.1:8000/api/v1/health
```

After every phase, use the checklist in:

```text
docs/phase-update-checklist.md
```

## Phase 5 - Prediction APIs, Analytics, and Reports

Phase 5 exposes protected endpoints for news analysis, image analysis, scan
history, user analytics, and PDF report generation.

```text
POST /api/v1/news/analyze
POST /api/v1/images/analyze
GET  /api/v1/history
GET  /api/v1/analytics/summary
GET  /api/v1/reports/{scan_id}
```

Manual endpoint examples are documented in:

```text
docs/phase-5-api-expansion.md
```

## Phase 6 - Modular React Frontend MVP

Phase 6 adds the React MVP with reusable components, protected routes, auth
screens, dashboard analytics, news analysis, image analysis, scan history, and
PDF report downloads.

The current frontend is an MVP version focused on system architecture, data
flow, and model stability. Future iterations will introduce advanced UI/UX
layouts, real-time animations, and a futuristic visual aesthetic.

Run the frontend:

```powershell
cd "C:\Users\TAMANNA M DIGARI\truelens\frontend"
npm install
npm run lint
npm run build
npm run dev
```

Open:

```text
http://127.0.0.1:5173
```

## Phase 7 — Full-Stack Integration & CORS Configuration

Phase 7 wires the frontend and backend together. The Vite dev server proxies `/api` requests to the FastAPI backend so that browser requests stay on the same origin (no CORS trouble). The backend independently exposes its own CORS middleware as a fallback for direct-access scenarios (deployment, mobile clients, etc.).

### Architecture — Request flow in development

```text
Browser  ──>  http://localhost:5173/api/v1/health
                  │
            Vite proxy (vite.config.js)
                  │
                  ▼
          http://127.0.0.1:8000/api/v1/health
                  │
            FastAPI / CORSMiddleware
                  │
                  ▼
             Response
```

Because the Vite proxy keeps everything on `localhost:5173`, cookies (SameSite=Lax) and bearer tokens work without cross-origin restrictions. If you skip the proxy (e.g., `VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1`), the backend CORS middleware handles it.

### Files introduced

| File | Purpose |
|------|---------|
| `frontend/.env` | Vite environment variables (`VITE_API_BASE_URL`) |
| `frontend/vite.config.js` | Vite dev server with `/api` proxy to the backend |
| `frontend/package.json` | Vite scripts use the native config loader for Windows compatibility |
| `backend/.env.example` | Documented template for backend secrets |

The frontend scripts include `--configLoader native`. This preserves the Vite
proxy while avoiding a temporary-config bundling failure on this Windows
workspace.

### Start the full stack

Open **two** terminals from the repository root.

**Terminal 1 — Backend API**

```powershell
cd "C:\Users\TAMANNA M DIGARI\truelens\backend"
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Verify it works:

```powershell
curl.exe http://127.0.0.1:8000/api/v1/health
```

**Terminal 2 — Frontend dev server**

```powershell
cd "C:\Users\TAMANNA M DIGARI\truelens\frontend"
npm run dev
```

Open `http://localhost:5173` in your browser. The Vite proxy forwards any `/api` request to the backend automatically.

### End-to-end integration test

1. Open `http://localhost:5173` — you should see the **Login** screen.
2. Click **Register** and create an account.
3. After registering you are redirected to the **Dashboard**.
4. Navigate to **News analyzer**, paste at least 20 characters of text, and click **Analyze text**.
5. Navigate to **Image analyzer**, upload a PNG/JPEG, and click **Analyze image**.
6. Check the **History** page — your scans should appear.
7. On the Dashboard, click the download icon on any recent scan to receive a PDF report.

### Troubleshooting

| Symptom | Likely cause |
|---------|-------------|
| `401 Unauthorized` on every request | The JWT secret in `backend/.env` was changed after tokens were issued. Delete `localStorage` in the browser and log in again. |
| `Network Error` / `ERR_CONNECTION_REFUSED` | The backend is not running on port 8000. Start it. |
| `CORS` errors in the browser console | The Vite proxy is not running. Use `npm run dev` (not `npx vite`). |
| MongoDB timeout | The `MONGODB_URI` in `backend/.env` is unreachable. Check your network and connection string. |

### CORS configuration reference

The backend `app/core/config.py` reads `BACKEND_CORS_ORIGINS` from the environment and parses it into a list:

```python
@property
def cors_origins(self) -> list[str]:
    return [origin.strip() for origin in self.backend_cors_origins.split(",") if origin.strip()]
```

The middleware in `main.py` passes this list to FastAPI's `CORSMiddleware` with `allow_credentials=True`. This means:

- Frontends hosted at any origin in the list can make credentialed requests.
- The production CORS list should only contains your deployed frontend URL (never `*` with credentials).
- The Vite proxy is the recommended dev approach; CORS is the fallback for production and direct-access scenarios.

## Phase 8 - Containerization and Deployment Preparation

Phase 8 adds production-oriented container files for both applications, a local
Docker Compose stack, backend readiness checks, a Render Blueprint, Railway
configuration, and Vercel SPA routing.

Local Docker architecture:

```text
Browser -> localhost:8080 -> Nginx -> backend:8000 -> MongoDB Atlas
```

Run after Docker Desktop is installed and started:

```powershell
cd "C:\Users\TAMANNA M DIGARI\truelens"
docker compose up --build
```

Open:

```text
http://localhost:8080
http://localhost:8000/api/v1/ready
```

The cloud deployment guide is documented in:

```text
docs/phase-8-containerization-deployment.md
```
