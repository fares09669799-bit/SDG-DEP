# SDG-DeP Backend (Phases 2–4)

Governed Research Intelligence API for **SDG-DeP** (*Sudanese Pound Devaluation Predictor*).

## Architecture & Production Readiness (Phase 4)
- **FastAPI + Pydantic v2 + SQLAlchemy 2.x + Alembic Migrations**
- **Termux & Local Portable Ready:** Uses SQLite (`sqlite:///./sdg_dep_phase2.db`) by default with zero local PostgreSQL/Redis installation required, while remaining compatible with PostgreSQL/Supabase via `DATABASE_URL` and `backend/alembic/`.
- **Cryptographic Authentication (`AUTH_REQUIRED=true` for production):**
  - PBKDF2-HMAC-SHA256 salted password hashing + HS256 signed JWT (`POST /api/v1/auth/login`, `GET /api/v1/auth/me`, `POST /api/v1/auth/users`).
  - Falls back to `X-SDG-Role` header only when `AUTH_REQUIRED=false` in local research mode.
- **Data Ingestion & Vintage Pipeline:**
  - `POST /api/v1/data/ingest`: CSV/JSON observation batch ingestion with epistemic classification (`observed`, `estimated`, `derived`, `revised`), automatic revision detection, Data Quality refresh, and immutable Audit logging.
- **Strict Governance Enforcement (`docs/aam-governance.md` & `docs/supabase-schema-alignment.md`):**
  - AAM only weights `APPROVED` models within documented `[min_bound, max_bound]` limits; no autonomous model approval.

## Running Migrations & Server Locally
```bash
cd backend
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

## Running Tests
```bash
cd backend
pytest -v
```
