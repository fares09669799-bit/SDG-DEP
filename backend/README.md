# SDG-DeP Backend (Phase 2)

Governed Research Intelligence API for **SDG-DeP** (*Sudanese Pound Devaluation Predictor*).

## Phase 2 Architecture & Boundaries
- **FastAPI + Pydantic v2 + SQLAlchemy 2.x**
- **Termux & Local Portable Ready:** Uses SQLite (`sqlite:///./sdg_dep_phase2.db`) by default with zero local PostgreSQL/Redis installation required, while remaining compatible with PostgreSQL via `DATABASE_URL`.
- **Strict Governance Enforcement:**
  - `docs/aam-governance.md`: AAM only weights `APPROVED` models within documented `[min_bound, max_bound]` limits; no autonomous model approval.
  - `docs/rbac-and-audit-governance.md`: Human Approval Gate requires `X-SDG-Role: principal` and completed checklist; all decisions and inference runs write append-only SHA-256 `Reproducibility Manifest` records to the Audit Center.
  - `docs/product-vision-and-methodology.md`: Seeded datasets are explicitly tagged `DEMO` and epistemically classified (`observed`, `estimated`, `derived`, `revised`).

## Running Locally
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate  |  Linux/Termux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Running Tests
```bash
cd backend
pytest -v
```
