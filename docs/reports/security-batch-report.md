# SDG-DeP — BATCH 1 Final Implementation & Verification Report

**Project:** SDG-DeP — Sudanese Pound Devaluation Predictor  
**Repository:** `https://github.com/fares09669799-bit/SDG-DEP` (`main`)  
**Base Commit (Unmodified in Git):** `d9071ec41ae22a60c05e9b3534b31a34523cba1165b8ec1c3d078a08b4f7f3e9`  
**Scope Executed:** BATCH 1 — Security Containment & RBAC Hardening ONLY (Local edits only; no commit, no push, no deploy, no live DB migration, no BATCH 2 Data Vintage work).

---

## 1. Complete 38-Endpoint Inventory & Final Enforced Authorization Matrix

Verified directly against `app.openapi()["paths"]`: **38 total HTTP endpoints** (`2` public + `36` protected).

| # | Method | Path | Enforced Access Level | Router Dependency / Guard |
|---|---|---|---|---|
| 1 | `GET` | `/health` | Public | Minimal non-secret system health metadata |
| 2 | `POST` | `/api/v1/auth/login` | Public | Verifies active user + PBKDF2-HMAC-SHA256 password hash |
| 3 | `GET` | `/api/v1/auth/me` | Authenticated (Active DB User) | Requires valid HS256 JWT + DB `is_active == True` + live DB `role` |
| 4 | `POST` | `/api/v1/auth/users` | Principal Only | `require_actor("principal")` + unique `USR-{uuid}` + audit real actor |
| 5 | `GET` | `/api/v1/dashboard/overview` | Authenticated (Any Role) | `get_role_context`; hides non-`APPROVED` models & audit `activities` from `viewer` |
| 6 | `GET` | `/api/v1/data/bundle` | Authenticated (Any Role) | `get_role_context` |
| 7 | `GET` | `/api/v1/data/quality` | Authenticated (Any Role) | `get_role_context` |
| 8 | `POST` | `/api/v1/data/events` | Principal + Analyst | `require_actor("principal", "analyst")` + real actor audit |
| 9 | `GET` | `/api/v1/data/readiness` | Authenticated (Any Role) | `get_role_context` |
| 10 | `GET` | `/api/v1/data/vintages/diff` | Authenticated (Any Role) | `get_role_context` |
| 11 | `POST` | `/api/v1/data/vintages` | Principal + Analyst | `require_actor("principal", "analyst")` + real actor audit |
| 12 | `POST` | `/api/v1/data/ingest` | Principal + Analyst | `require_actor("principal", "analyst")` + real actor audit |
| 13 | `GET` | `/api/v1/economics/analytics` | Authenticated (Any Role) | `get_role_context` |
| 14 | `GET` | `/api/v1/regimes/timeline` | Authenticated (Any Role) | `get_role_context` |
| 15 | `POST` | `/api/v1/regimes/recompute` | Principal + Analyst | `require_actor("principal", "analyst")` + real actor audit |
| 16 | `GET` | `/api/v1/models` | Authenticated (Role-Filtered) | `get_role_context`; `viewer` receives `APPROVED` models only |
| 17 | `GET` | `/api/v1/aam/overview` | Authenticated (Role-Filtered) | `get_role_context`; `models` filtered to `APPROVED & aam_eligible` |
| 18 | `POST` | `/api/v1/aam/recompute` | Principal + Analyst | `require_actor("principal", "analyst")` + real actor audit |
| 19 | `GET` | `/api/v1/predictions/sandbox/templates` | Authenticated (Any Role) | `get_role_context` |
| 20 | `POST` | `/api/v1/predictions/sandbox` | Principal + Analyst | `require_roles("principal", "analyst")` |
| 21 | `GET` | `/api/v1/predictions/{horizon}/backtest` | Authenticated (Any Role) | `get_role_context` |
| 22 | `POST` | `/api/v1/predictions/run` | Principal + Analyst | `require_actor("principal", "analyst")` + real actor audit |
| 23 | `GET` | `/api/v1/predictions/{horizon}` | Authenticated (Any Role) | `get_role_context` |
| 24 | `GET` | `/api/v1/warnings/thresholds` | Authenticated (Any Role) | `get_role_context` |
| 25 | `POST` | `/api/v1/warnings/thresholds` | Principal + Analyst | `require_actor("principal", "analyst")` + real actor audit |
| 26 | `GET` | `/api/v1/experiments` | Principal + Analyst | `require_roles("principal", "analyst")` (Viewer 403) |
| 27 | `POST` | `/api/v1/experiments` | Principal + Analyst | `require_actor("principal", "analyst")` + real actor audit |
| 28 | `POST` | `/api/v1/experiments/{exp_id}/submit` | Principal + Analyst | `require_actor("principal", "analyst")` + real actor audit |
| 29 | `GET` | `/api/v1/approvals` | **Principal + Analyst Only** | `require_roles("principal", "analyst")` (Viewer 403) |
| 30 | `POST` | `/api/v1/approvals/{request_id}/decide` | Principal Only | `require_actor("principal")` + service check + real actor audit |
| 31 | `GET` | `/api/v1/audit` | **Principal + Analyst Only** | `require_roles("principal", "analyst")` (Viewer 403) |
| 32 | `GET` | `/api/v1/audit/verify/{manifest_hash}` | **Principal + Analyst Only** | `require_roles("principal", "analyst")` (Viewer 403) |
| 33 | `GET` | `/api/v1/reports` | Authenticated (Role-Filtered) | `get_role_context`; `viewer` sees `PUBLISHED` only |
| 34 | `POST` | `/api/v1/reports` | Principal + Analyst | `require_actor("principal", "analyst")` + real actor audit |
| 35 | `POST` | `/api/v1/reports/{report_id}/submit` | Principal + Analyst | `require_actor("principal", "analyst")` + real actor audit |
| 36 | `GET` | `/api/v1/reports/{report_id}/manifest` | Authenticated (IDOR Hardened) | `get_role_context`; `viewer` rejected (`403`) unless `status == "PUBLISHED"` |
| 37 | `GET` | `/api/v1/reports/{report_id}/export` | Authenticated (IDOR Hardened) | `get_role_context`; `viewer` rejected (`403`) unless `status == "PUBLISHED"` |
| 38 | `GET` | `/api/v1/system/supabase-status` | **Principal Only** | `require_roles("principal")` (Analyst/Viewer 403) |

---

## 2. Implementation Summary by Unit (1A–1G)

### Unit 1A — Configuration, Fixed HS256 JWT & Env Template
- **`backend/app/core/config.py`**:
  - Added `allow_header_role_fallback`, `allow_demo_seed`, `auto_create_tables`, `jwt_algorithm="HS256"`, `jwt_issuer`, `jwt_audience`, and `cors_allowed_headers`.
  - Added `validate_runtime_security()` and `@model_validator` fail-fast validation rejecting staging/production startup if `auth_required=False`, `allow_header_role_fallback=True`, `allow_demo_seed=True`, `demo_mode=True`, `auto_create_tables=True`, wildcard CORS, or weak/ephemeral/placeholder `jwt_secret_key`.
- **`backend/app/core/security.py`**:
  - Fixed algorithm verification (`header.get("alg") == "HS256"`, `typ == "JWT"`, no `crit` header).
  - Enforced `iss`, `aud`, `exp`, `nbf`, `iat`, `sub`, and valid role claim check inside `decode_access_token`; suppressed internal error details in `401` responses.
- **`.env.example`**: Documented all security flags, issuer/audience settings, and non-production seeding guidance.

### Unit 1B — RBAC Context & Real-Time DB User Verification
- **`backend/app/core/governance.py`**:
  - Replaced default `"principal"` fallback with strict least-privilege `"viewer"` when in non-production header fallback mode.
  - Added `ActorContext` and `get_actor_context()` so every Bearer JWT request queries `ResearchUserORM` in DB, verifies `is_active == True`, and derives permissions strictly from authoritative `user.role` in DB (ignoring JWT `role` claim and ignoring `X-SDG-Role` header).
  - Rejected malformed `Authorization` headers with `401` without falling back to `X-SDG-Role`.
  - Added `require_actor(*allowed)` alongside `require_roles(*allowed)` so endpoints record authentic actor identities (`full_name`, `email`).

### Unit 1C — Startup DDL, Demo Seed & CORS Containment
- **`backend/app/main.py`**:
  - Calls `validate_runtime_security(settings)` on startup.
  - Gates `Base.metadata.create_all` behind `auto_create_tables` (non-prod, non-test) and `seed_demo_data` behind explicit `allow_demo_seed and demo_mode` in `development` only.
  - Replaced `allow_headers=["*"]` with `settings.cors_allowed_headers`.
- **`backend/app/services/seed.py`**:
  - Added `is_production_like(settings)` refusal guard and explicit `DEV_RESEARCH_PASSWORD` requirement outside test fixtures (`dev_password` parameter), plus explicit CLI entrypoint (`python -m app.services.seed`). Existing DB accounts/passwords are untouched.

### Unit 1D — Auth, Approvals, Audit & Reports Hardening
- **`backend/app/api/v1/auth.py`**:
  - `GET /me`: enforces active DB lookup (`is_active == True`) and live DB `role`.
  - `POST /users`: uses collision-free `USR-{uuid4().hex[:10].upper()}` IDs, domain/email syntax check, and real actor audit logging (`actor.full_name`).
- **`backend/app/api/v1/approvals.py` & `backend/app/services/approval_service.py`**:
  - `GET /approvals`: restricted to `require_roles("principal", "analyst")`.
  - `POST /{request_id}/decide`: enforced via `require_actor("principal")` and writes real `actor_name`/`actor_email` instead of hardcoded `"Principal Researcher"`.
- **`backend/app/api/v1/audit_reports.py` & `backend/app/services/report_service.py`**:
  - `GET /audit` and `GET /audit/verify/{manifest_hash}` restricted to `require_roles("principal", "analyst")`.
  - `GET /reports/{id}/manifest` and `GET /reports/{id}/export` now require `get_role_context` and enforce `status == "PUBLISHED"` for `viewer` inside `build_report_manifest_bundle`, eliminating IDOR leakage of `DRAFT`/`IN_REVIEW` reports.
  - Draft creation & submission record authentic `actor_name`.

### Unit 1E — Domain & System Routers Hardening + Real Actor Audit Trail
- Updated all remaining routers and services to close unauthenticated read gaps, enforce Principal Researcher permissions, redact viewer audit snippets, and log authentic actor names:
  - `backend/app/api/v1/system.py` (`GET /supabase-status` -> `require_roles("principal")`).
  - `backend/app/api/v1/dashboard.py` (redacts `activities` / `AuditEventORM` feed when `role == "viewer"`).
  - `backend/app/api/v1/models_aam.py` (`GET /aam/overview` -> `get_role_context`; `POST /aam/recompute` passes `actor.full_name`).
  - `backend/app/api/v1/data_center.py` (`bundle`, `quality`, `readiness`, `vintages/diff` -> `get_role_context`; `events`, `vintages`, `ingest` pass `actor.full_name`).
  - `backend/app/api/v1/economics.py` (`GET /analytics` -> `get_role_context`).
  - `backend/app/api/v1/regimes.py` (`GET /timeline` -> `get_role_context`; `POST /recompute` logs `actor.full_name`).
  - `backend/app/api/v1/predictions.py` (`sandbox/templates`, `{horizon}/backtest`, `{horizon}` -> `get_role_context`; `POST /run` passes `actor.full_name`).
  - `backend/app/api/v1/warnings.py` (`GET /thresholds` -> `get_role_context`; `POST /thresholds` logs `actor.full_name`).
  - `backend/app/api/v1/experiments.py` (`POST` & `submit` log `actor.full_name`).
  - `backend/app/services/{aam_service,vintage_service,ingestion_service,forecast_service}.py` (accept and log `actor_name`).

### Unit 1F — Frontend Store, API Client 401 Handling & Role UI Containment
- **`frontend/src/stores/usePlatformStore.ts`**: Defaulted `roleContext` to `'viewer'`, locked `setRoleContext` while signed in via JWT, reset `roleContext` to `'viewer'` on `clearAuthSession()`, and added `authNotice`.
- **`frontend/src/services/api/client.ts`**: Stopped sending `X-SDG-Role` when `authToken` is present; automatically clears stale sessions on HTTP `401` and sets `authNotice` so expired/revoked sessions degrade gracefully.
- **`frontend/src/components/layout/Header.tsx`**: Disabled header role selector when signed in via JWT (`authUser != null`) and renders `authNotice` banner when auth is required/expired.
- **`frontend/src/pages/{ApprovalCenterPage,AuditCenterPage,SettingsPage}.tsx`**: Gated restricted queries (`approvals`, `audit`, `supabase-status`) cleanly by `roleContext` and surfaced clear restricted/expired-session notices without UI crashes.

### Unit 1G — Verification & Test Suite Updates
- **`backend/tests/conftest.py`**: Explicit isolated `app_env="test"` + `dev_password` + clean settings restoration.
- Updated 4 legacy tests (`test_governance_and_api.py`, `test_phase3_engines.py`, `test_phase4_auth_and_ingestion.py`, `test_phase5_6_7.py`) only where tests previously relied on anonymous/default `"principal"` access to `/audit`, `/audit/verify/...`, `/system/supabase-status`, or anonymous approval attribution.
- Added **`backend/tests/test_security_hardening.py`** (7 security test suites covering production fail-fast, seed refusal, viewer least-privilege default, full 36-endpoint `401` sweep under `AUTH_REQUIRED=true`, role matrix, DB real-time revocation/downgrade, JWT alg/iss/aud/exp forgery rejection, collision-free user IDs, and real actor audit attribution).

---

## 3. Observed Test & Build Results

1. **Backend Test Suite (`backend\.venv\Scripts\python.exe -m pytest -v`):**
   - **Result:** **`22 passed, 0 failed, 0 skipped`** (`15` existing tests updated for strict RBAC + `7` new tests in `test_security_hardening.py`) in `8.75s` (1 warning: Starlette `httpx` deprecation).
   - Run environment: isolated in-memory SQLite (`sqlite:///:memory:`); production database untouched.

2. **Frontend TypeScript Check & Production Build (`tsc -b && vite build` via `npm.cmd run build`):**
   - **Result:** **Exited with code `0`** (`2107 modules transformed`, built `dist/` cleanly in `32.23s`).

---

## 4. Residual Risks & Notes Before Moving Further

1. **Stateless JWT Logout / Per-Token Revocation List:** Disabling `user.is_active` or changing `user.role` in DB invalidates access immediately across all endpoints. However, explicit "Sign Out" on the frontend currently clears client memory without server-side token blocklisting (tokens remain valid until `exp` if captured externally unless account is deactivated or `jwt_secret_key` rotated). Acceptable for BATCH 1; token `jti` blocklist can be added later if required.
2. **Login Rate Limiting / Brute-Force Protection:** `POST /api/v1/auth/login` checks password hashes cleanly without leaking secrets, but relies on upstream/reverse-proxy rate limiting or future middleware (recommended before public internet deployment).
3. **Local Development Startup Notice:** Because `ALLOW_DEMO_SEED` and `AUTO_CREATE_TABLES` default to `false` in `config.py`, bootstrapping a brand-new local SQLite dev database requires either setting `ALLOW_DEMO_SEED=true`, `AUTO_CREATE_TABLES=true`, and `DEV_RESEARCH_PASSWORD=...` in `.env` (for `APP_ENV=development`), or running Alembic migrations + `python -m app.services.seed`. Existing `sdg_dep_phase2.db` and existing users are unaffected.
4. **In-Scope Guardrail Compliance:** No commits, pushes, deployments, AI training, or real DB migrations were performed. Data Vintage (`BATCH 2`) remains untouched.

**STOPPING HERE FOR PRINCIPAL RESEARCHER REVIEW AND APPROVAL.**
