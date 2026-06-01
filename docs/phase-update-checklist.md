# Phase Update Checklist

Run this checklist after every completed phase before moving on.

## Backend Terminal

```powershell
cd "C:\Users\TAMANNA M DIGARI\truelens\backend"
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest ..\tests
.\.venv\Scripts\python.exe -m ruff check .
```

## Frontend Terminal

```powershell
cd "C:\Users\TAMANNA M DIGARI\truelens\frontend"
npm install
npm run lint
npm run build
npm audit
```

## Git Snapshot

If the checks pass:

```powershell
cd "C:\Users\TAMANNA M DIGARI\truelens"
git status
git add .
git commit -m "Complete phase X"
```

Replace `X` with the phase number. If the project has not been initialized as a
Git repository yet, run `git init` once before the first commit.

## Docker Check

After Docker Desktop is installed and running:

```powershell
cd "C:\Users\TAMANNA M DIGARI\truelens"
docker compose config
docker compose up --build
```
