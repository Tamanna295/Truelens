# Phase 6 - Modular React Frontend MVP

## Objective

Create the functional React MVP that consumes the stateless FastAPI backend.
This phase emphasizes clean architecture, predictable data flow, and reusable
components rather than final visual polish.

## No New Secrets

Phase 6 does not require any new API keys or tokens.

The frontend reads only:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

Do not put MongoDB credentials or JWT secrets in the frontend environment file.
Those secrets belong only in `backend/.env`.

## Frontend Architecture

```text
frontend/src/
  components/   reusable UI primitives and scan table
  hooks/        authentication and asynchronous data hooks
  layouts/      authenticated application shell
  pages/        route-level workflows
  routes/       route definitions and protected-route gate
  services/     Axios instance and API service modules
  utils/        formatting and download helpers
```

## MVP Routes

```text
/login
/register
/dashboard
/news
/images
/history
```

## Checkpoint

Backend terminal:

```powershell
cd "C:\Users\TAMANNA M DIGARI\truelens\backend"
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Frontend terminal:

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

Register with a local test account, submit a news scan, open the dashboard, and
download the report from history.
