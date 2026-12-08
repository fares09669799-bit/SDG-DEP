# SDG-DeP — RBAC, Approvals & Audit Governance (`docs/rbac-and-audit-governance.md`)

## 1. Target Roles (UX Perspective — Phase 1)
1. **Principal Researcher:** Full oversight, model/threshold/report approval authority, AAM constraint governance, model suspension.
2. **Research Analyst:** Data & quality diagnostics, economic/regime analysis, experiment execution, forecast triggers, report drafting, submitting approval requests.
3. **Read-only Viewer:** Read-only access to approved outputs, validated warning summaries, and published reports.

*Note: Authentication is a future backend concern. Phase 1 provides role-context previewing without fake authentication or fake backend claims.*

## 2. Immutable Audit & Reproducibility Contract
- Every forecast run, AAM weight snapshot, fallback event, data vintage revision, and approval decision generates a structured record visible in `/audit`.
- Reports in `/reports` bind to frozen snapshots and `Reproducibility Manifest` metadata (`Data Vintage ID`, `Model Versions`, `AAM Policy Version`).

## 3. Phase 1 Engineering Boundaries
- Frontend-only architecture in `frontend/` using clean separation between `services/mock/` and future `services/api/`.
- No backend (FastAPI), database (PostgreSQL), cache (Redis), or live ML training implemented in Phase 1.
- Compatible with Android Termux environments (pure JS/TS tooling; no fragile native binary dependencies where avoidable).
