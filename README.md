# ApplyFlow

ApplyFlow is an AI-powered job search + auto-application platform.

It starts by asking the candidate what they are looking for, then filters, scores, and only auto-applies to high-fit roles.

## What is implemented

- Web app starter (React + Vite)
- iPhone/Android starter (Expo React Native)
- FastAPI backend with core entities and endpoints
- JWT authentication and protected user-scoped endpoints
- Resume parsing scaffold
- Weighted AI fit scoring
- Redis-backed automatic queueing for high-fit jobs
- Worker with ATS adapters for Greenhouse, Lever, and Workday (Playwright)
- Dashboard analytics endpoint

## Monorepo layout

```
apps/
	web/
	mobile/
services/
	api/
	worker/
shared/
	docs/
```

## Core API endpoints

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `GET /api/v1/onboarding/me`
- `POST /api/v1/onboarding/preferences`
- `POST /api/v1/resume/parse`
- `POST /api/v1/jobs/ingest`
- `GET /api/v1/jobs/matches`
- `POST /api/v1/applications/auto-queue`
- `GET /api/v1/applications/dashboard`

All non-auth endpoints require `Authorization: Bearer <token>`.

## Local run (Codespaces)

### Option A: Docker compose

```bash
docker compose up
```

Services:
- API: `http://localhost:8000`
- Web: `http://localhost:5173`
- Postgres: `localhost:5432`
- Redis: `localhost:6379`

### Option B: Run each service manually

Backend API:
```bash
cd services/api
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Seed sample jobs:
```bash
cd services/api
PYTHONPATH=. python scripts/seed_jobs.py
```

Worker:
```bash
cd services/worker
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
DATABASE_URL=postgresql+psycopg://applyflow:applyflow@localhost:5432/applyflow REDIS_URL=redis://localhost:6379/0 python worker.py
```

Web app:
```bash
cd apps/web
npm install
npm run dev
```

Mobile app:
```bash
cd apps/mobile
npm install
npm run start
```

## Product behavior safeguards

- User intent/preferences are captured first
- Auto-apply requires `auto_apply_enabled=true`
- Auto-queue applies minimum fit score + daily cap
- Duplicate applications are prevented by `(user_id, job_id)` checks

## Automation details

Adapters now exist for:
- Greenhouse
- Lever
- Workday

Important:
- ATS forms vary heavily by company; adapter logic is intentionally conservative.
- Unsupported or blocked flows are marked `needs_review` instead of failing silently.
- Keep platform terms and legal constraints in mind before enabling broad full-auto behavior.

## CI/CD and deployment

- CI workflow: `.github/workflows/ci.yml`
- Preview container workflow: `.github/workflows/deploy-preview.yml`
- Production env template: `.env.example`
- Container builds:
	- `services/api/Dockerfile`
	- `services/worker/Dockerfile`
	- `services/web.Dockerfile`

## Docs

- `shared/docs/ARCHITECTURE.md`
- `shared/docs/ROADMAP.md`
