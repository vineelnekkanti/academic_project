# AcademiCode — AI-Powered Academic Coding Platform

> Pilot: Fall 2026 · 2 courses · ~75 students · Python + R

## What It Does

AcademiCode is a unified platform for university coding education that combines:

- **In-browser coding IDE** for Python and R
- **AI-powered auto-grading** (deterministic test cases + GPT-4o-mini rubric scoring)
- **AI tutor** that gives hints in practice mode (never in exams, never gives answers)
- **Human-in-the-loop grading queue** so professors and TAs approve/override before release
- **Homework, exam, and feedback management** in one place
- **Immutable audit trail** for all grading decisions

## Tech Stack

| Layer | Technology |
|---|---|
| Backend API | Python 3.11+ / FastAPI |
| Database | PostgreSQL + SQLAlchemy (async) + Alembic |
| Frontend | React 18 + Vite + TypeScript |
| Code Editor | Monaco Editor |
| AI Provider | OpenAI GPT-4o-mini |
| Code Sandbox | Docker-isolated Python/R runners |
| Hosting | GCP Cloud Run + Cloud SQL |
| CI/CD | GitHub Actions |
| IaC | Terraform |

## Quick Start (Local Development)

### Prerequisites
- Docker Desktop
- Python 3.11+
- Node.js 20+
- A `.env` file (copy from `.env.example` and fill in values)

### 1. Start infrastructure
```bash
docker-compose up -d db
```

### 2. Run backend
```bash
cd backend
python -m venv .venv
.venv/Scripts/activate        # Windows
# source .venv/bin/activate   # Mac/Linux
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

### 3. Run frontend
```bash
cd frontend
npm install
npm run dev
```

### 4. Run code sandboxes
```bash
docker-compose up -d python-runner r-runner
```

### 5. Or run everything with Docker Compose
```bash
docker-compose up --build
```

Backend API: http://localhost:8000  
API Docs: http://localhost:8000/docs  
Frontend: http://localhost:5173  

## Project Structure

```
project1/
├── backend/          # FastAPI application
│   ├── app/
│   │   ├── api/      # Route handlers
│   │   ├── core/     # Security, RBAC, middleware
│   │   ├── models/   # SQLAlchemy ORM models
│   │   ├── schemas/  # Pydantic request/response schemas
│   │   └── services/ # Business logic
│   ├── alembic/      # Database migrations
│   └── tests/        # Unit + integration tests
├── frontend/         # React + Vite SPA
│   └── src/
│       ├── components/
│       ├── pages/
│       ├── services/ # API client
│       └── store/    # Auth state
├── sandbox/
│   ├── python_runner/ # Isolated Python execution container
│   └── r_runner/      # Isolated R execution container
├── infrastructure/
│   └── terraform/    # GCP Cloud Run + Cloud SQL
└── .github/
    └── workflows/    # CI/CD pipelines
```

## Environment Variables

Copy `.env.example` to `.env`. Required variables:

- `APP_SECRET_KEY` — random 32-char string
- `JWT_SECRET_KEY` — separate random 32-char string  
- `DATABASE_URL` — PostgreSQL connection string  
- `OPENAI_API_KEY` — from platform.openai.com  
- `SMTP_USER` / `SMTP_PASSWORD` — for email notifications  

## Running Tests

```bash
cd backend
pytest tests/ -v --cov=app --cov-report=html
```

## Seed Demo Data + Smoke Test

Use these scripts to populate a deterministic demo dataset and validate core API flows.

### 1. Seed demo data
```bash
cd backend
python scripts/seed_demo_data.py
```

This creates:
- Demo professor account
- Demo student account
- One active course
- One published assignment with runnable test cases
- One published exam with one question

### 2. Run API smoke test
```bash
cd backend
python scripts/smoke_test_api.py --base-url http://localhost:8000
```

The smoke test validates:
- API health
- Professor/student login
- Course and assignment discovery
- Code preview run
- Assignment submission + retrieval
- Optional exam session + exam submission path

## Default Role Hierarchy

```
Platform Admin → Professor → TA → Student
```

Each professor owns their course space. TAs are granted per-course access by professors. Students cannot access admin functions.

## Key Design Decisions

- **Modular monolith for MVP** — single deployable app with bounded module interfaces; split to microservices post-pilot if needed
- **Deterministic grading first** — test-case grading always runs; AI scoring is secondary and optional
- **Human-in-the-loop always for exams** — all exam grades require professor approval before release
- **AI disabled in exams** — enforced at API and UI layers simultaneously
- **Immutable audit trail** — grade changes, overrides, and appeals are permanently logged
- **Config-driven rubrics** — grading logic is data, not code

## Pilot Notes

- US-only GCP hosting (FERPA alignment)
- $0–$50/month budget target  
- AI token quotas enforced per student and per course  
- Encryption at rest deferred for pilot (accepted risk); transit TLS enforced  

## License

Proprietary — Venkata + Biagio pilot project. All rights reserved.
