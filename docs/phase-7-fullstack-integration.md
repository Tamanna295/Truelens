# Phase 7 - Full-Stack Integration and CORS

## Objective

Wire the React frontend and FastAPI backend together so they communicate
reliably in development and deployment.

## Architecture

The Vite dev server (`npm run dev`) proxies requests under `/api` to the
FastAPI backend running on port 8000. Browser traffic stays on the frontend
origin during local development.

```text
Browser -> localhost:5173/api/v1/health
              |
          Vite proxy
              |
              v
          127.0.0.1:8000/api/v1/health
```

For direct-access scenarios such as deployment and mobile clients, the backend
also exposes FastAPI's `CORSMiddleware`. Allowed origins are configured through
the `BACKEND_CORS_ORIGINS` environment variable.

## Files Created or Modified

| File | Change |
| `frontend/.env` | Uses `VITE_API_BASE_URL=/api/v1` for local development |
| `frontend/.env.example` | Documents the proxy-based frontend setting |
| `frontend/vite.config.js` | Proxies `/api` to `http://127.0.0.1:8000` |
| `frontend/package.json` | Uses Vite's native config loader on Windows |
| `backend/.env.example` | Documents backend runtime variables |
| `README.md` | Documents the Phase 7 workflow |

## Windows Config Loader

The frontend scripts use `--configLoader native`. This avoids an esbuild
temporary-config bundling failure on this Windows workspace while preserving
the Vite proxy.

## Verification

1. Start the backend:
   `.\.venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000`
2. Start the frontend: `npm run dev` from `frontend/`.
3. Open `http://localhost:5173`.
4. Register and confirm the dashboard loads.
5. Run a news analysis and confirm the result is shown.
6. Visit History and confirm the scan is listed.
7. Download a report and confirm a PDF is received.
8. Upload an image after the Phase 3 image checkpoint is installed.

## Health Check

```powershell
Invoke-RestMethod http://localhost:5173/api/v1/health | ConvertTo-Json
```

Expected database status:

```json
"database": "connected"
```
