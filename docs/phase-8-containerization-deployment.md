# Phase 8 - Containerization and Deployment Preparation

## Objective

Package TrueLens for repeatable local execution and prepare the decoupled
frontend and backend for cloud deployment.

## No New API Keys

Local Docker execution does not require a new API key or platform token.

Cloud deployment requires entering these existing backend secrets in the
provider dashboard:

```text
MONGODB_URI
JWT_SECRET_KEY
```

Never commit either value. The frontend receives only the public API URL.

## Container Architecture

```text
Browser -> localhost:8080
             |
           Nginx
             |
       /api proxy to backend:8000
             |
          FastAPI -> MongoDB Atlas
```

The backend image uses one Uvicorn worker by default. Torch model instances are
cached per process, so increasing worker count also increases memory usage.

## Readiness and Liveness

```text
GET /api/v1/health  -> liveness; API process responds even if MongoDB is down
GET /api/v1/ready   -> readiness; returns 503 until MongoDB responds
```

Deployment platforms use `/api/v1/ready` before shifting traffic to a new
backend instance.

## Local Docker Execution

Docker Desktop is not currently installed on this Windows machine. Install and
start Docker Desktop before running:

```powershell
cd "C:\Users\TAMANNA M DIGARI\truelens"
docker compose up --build
```

Open:

```text
http://localhost:8080
http://localhost:8000/api/v1/health
http://localhost:8000/api/v1/ready
```

Stop the stack:

```powershell
docker compose down
```

Remove the generated-report volume only when you intentionally want to delete
container-generated reports:

```powershell
docker compose down --volumes
```

## Model Artifact Strategy

The MVP explicitly versions:

```text
backend/ml_models/fake_news_pipeline.joblib
backend/ml_models/image_forgery_efficientnet_b0.pt
```

These files are small enough for the portfolio MVP. When future checkpoints
become larger, store immutable model versions in object storage or a model
registry and download a pinned version during deployment.

## Backend Deployment - Render

The root-level `render.yaml` Blueprint configures the API service.

1. Push the repository to GitHub, GitLab, or Bitbucket.
2. In Render, create a Blueprint from the repository.
3. Enter `MONGODB_URI` when prompted.
4. Set `BACKEND_CORS_ORIGINS` to the deployed frontend origin, such as:

```text
https://your-truelens-frontend.vercel.app
```

5.Keep `WEB_CONCURRENCY=1` until memory profiling justifies more workers.
6.Confirm the health-check path is `/api/v1/ready`.

Render web services must bind to `0.0.0.0` and the platform-provided `PORT`.
The backend Dockerfile already does both.

For MongoDB Atlas allowlisting, open the Render service's **Connect >
Outbound** tab and add the listed CIDR ranges to Atlas Network Access. Render
also offers dedicated outbound IPs on eligible paid plans.

## Backend Deployment - Railway Alternative

1. Create a Railway service from the repository.
2. Set the service root directory to `/backend`.
3. Set the config-file path to `/backend/railway.json`.
4. Add these variables in the Railway dashboard:

```text
APP_ENV=production
BACKEND_CORS_ORIGINS=https://your-truelens-frontend.vercel.app
MONGODB_URI=<your Atlas URI>
MONGODB_DB_NAME=truelens
JWT_SECRET_KEY=<random secret>
AUTH_COOKIE_SECURE=true
AUTH_COOKIE_SAMESITE=none
WEB_CONCURRENCY=1
```

5.Generate a public Railway domain.
6.Confirm `/api/v1/ready` returns HTTP `200`.

Railway injects `PORT`; the Dockerfile consumes it. Railway static outbound IPs
are available on the Pro plan for Atlas allowlisting.

## Frontend Deployment - Vercel

1. Import the repository into Vercel.
2. Set the Vercel project root directory to `frontend`.
3. Confirm the framework preset is Vite.
4. Add this public build-time environment variable:

```text
VITE_API_BASE_URL=https://your-backend-domain/api/v1
```

5.Deploy.

The committed `frontend/vercel.json` rewrite sends SPA deep links such as
`/dashboard` back to `index.html`.

## Verification

Run before deployment:

```powershell
cd "C:\Users\TAMANNA M DIGARI\truelens\backend"
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest ..\tests
.\.venv\Scripts\python.exe -m ruff check .

cd "C:\Users\TAMANNA M DIGARI\truelens\frontend"
npm install
npm run lint
npm run build
npm audit
```

After deployment, verify:

```text
GET https://your-backend-domain/api/v1/ready
```

Then register a user, run a news scan, run an image scan, open History, and
download a PDF report from the deployed frontend.
