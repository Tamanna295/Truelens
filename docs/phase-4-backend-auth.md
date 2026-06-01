# Phase 4 - FastAPI Backend Core, Database Integration, and JWT Auth

## Objective

Create the production-style backend foundation: FastAPI app lifecycle, settings
management, CORS, MongoDB connection management, password hashing, stateless JWT
auth, and protected-route dependencies.

## Files Created or Modified

- `backend/main.py`
- `backend/app/core/config.py`
- `backend/app/services/db.py`
- `backend/app/utils/security.py`
- `backend/app/auth/jwt_handler.py`
- `backend/app/auth/dependencies.py`
- `backend/app/models/user.py`
- `backend/app/services/user_service.py`
- `backend/app/routes/auth.py`
- `backend/app/routes/health.py`
- `backend/.env.example`
- `backend/pyproject.toml`
- `tests/test_app.py`
- `tests/test_config.py`
- `tests/test_jwt_handler.py`
- `tests/test_security.py`

## API Endpoints

```text
GET  /api/v1/health
POST /api/v1/auth/register
POST /api/v1/auth/login
POST /api/v1/auth/logout
GET  /api/v1/auth/me
```

## Why This Architecture

The FastAPI routes are thin. They validate request bodies, translate service
errors into HTTP responses, and delegate business logic to services. This keeps
auth reusable when later phases add scan history, analytics, and prediction
endpoints.

JWT handling is stateless. Login returns a bearer token and also sets an
HTTP-only cookie for browser clients. Protected routes accept either the bearer
token or the cookie, which lets the frontend choose the safest auth strategy for
its deployment model.

MongoDB is accessed through a lifecycle-managed Motor service. The app can boot
and expose `/health` even if MongoDB is unavailable, while auth endpoints still
require a working database.

## Local Checkpoint

From the backend terminal:

```powershell
cd "C:\Users\TAMANNA M DIGARI\truelens\backend"
.\.venv\Scripts\python.exe -m pytest ..\tests
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Open:

```text
http://127.0.0.1:8000/docs
http://127.0.0.1:8000/api/v1/health
```

## MongoDB Requirement

Registration and login require a reachable MongoDB instance. Add a real Atlas
URI to `backend/.env` before testing auth manually:

```env
MONGODB_URI=mongodb+srv://<username>:<password>@<cluster-url>/truelens
MONGODB_DB_NAME=truelens
JWT_SECRET_KEY=<generate-a-long-random-secret>
```
