# Phase 1 - Project Infrastructure and Environment Setup

## Objective

Create the TrueLens monorepo foundation with a decoupled backend and frontend, dependency manifests, environment examples, and empty directories for future modules.

## Files Created

- `backend/requirements.txt` defines the FastAPI, MongoDB, security, NLP, computer vision, reporting, and developer dependencies.
- `backend/.env.example` documents required backend runtime configuration without committing secrets.
- `frontend/package.json` defines the Vite React dependency surface and scripts.
- `frontend/.env.example` documents the frontend API base URL.
- `.gitignore` keeps generated dependencies, virtual environments, secrets, and model binaries out of Git.
- `README.md` documents the MVP-first architecture and setup commands.

## Why This Structure Matters

The backend is designed as an independent REST API. This keeps authentication, database access, model inference, credibility analysis, analytics, and report generation behind stable HTTP contracts. The frontend can later be redesigned with a more advanced visual system without rewriting backend services.

The frontend is split into `components`, `pages`, `layouts`, `services`, `hooks`, `utils`, `assets`, and `routes` from day one. That structure prevents API calls, route protection, reusable UI, and page-level orchestration from becoming tangled as features grow.

Heavy ML dependencies are present in `requirements.txt`, but future inference code should load models through dedicated services at application startup or lazy singleton boundaries. This avoids loading large NLP and vision models on every request.

## Checkpoint

From the repository root:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
python -m pip check
```

Then:

```powershell
cd ..\frontend
npm install
npm run lint
```

No backend routes or React source files are expected yet in Phase 1.
