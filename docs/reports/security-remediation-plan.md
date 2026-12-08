# SDG-DeP — BATCH 1: Security Audit & Remediation Plan (Phase 1 & Phase 2)

**Project:** SDG-DeP — Sudanese Pound Devaluation Predictor  
**Repository:** `https://github.com/fares09669799-bit/SDG-DEP` (`main`)  
**Local Path:** `C:\Users\R\Downloads\المشروع`  
**Stage:** BATCH 1 — Security Containment & RBAC Hardening (Audit & Plan Only; awaiting Principal Researcher approval before implementation)  
**Scope Exclusion:** Data Vintage / Revision Architecture (BATCH 2), Forecasting / Backtesting / AI Training, Warning Threshold calibration, Database Schema overhaul (BATCH 5), CI/Docs overhaul (BATCH 7–8).

---

## 1. Repository & Environment Verification (Read-Only Check)

Verified prior to drafting this plan:

- **Actual Path:** `C:\Users\R\Downloads\المشروع`
- **Git Branch:** `main`
- **Local `HEAD`:** `d9071ec41ae22a60c05e9b3534b31a34523cba1165b8ec1c3d078a08b4f7f3e9`
- **Remote (`origin`):** `https://github.com/fares09669799-bit/SDG-DEP.git`
- **Remote `HEAD` & `refs/heads/main`:** `d9071ec41ae22a60c05e9b3534b31a34523cba1165b8ec1c3d078a08b4f7f3e9` (in sync with local `HEAD`)
- **Tracked Modifications:** None (`0` modified tracked files)
- **Untracked Files:** `docs/reports/repository-integrity-audit.md` (created in BATCH 0)
- **Baseline Tests (BATCH 0):** `pytest -v` (`15 passed`), `tsc -b --noEmit` (passed)

---

## 2. Executive Security Audit Findings

Inspection of the current codebase confirms F-08, F-09, and F-10 from BATCH 0 and uncovers additional critical JWT, RBAC, IDOR, startup, and frontend session flaws:

### 2.1 Authentication Configuration & Fail-Fast Gaps (F-08)
- In `backend/app/core/config.py`:
  - `app_env: str = "development"`, `auth_required: bool = False`, `demo_mode: bool = True`.
  - `jwt_secret_key: str = Field(default_factory=lambda: secrets.token_hex(32))` generates a new random ephemeral key on every process restart when `JWT_SECRET_KEY` is omitted, silently invalidating active tokens on restart and masking missing configuration.
  - No `@model_validator` or startup validator exists to fail fast when `app_env` is `"production"` or `"staging"` and `auth_required` is `False`, `jwt_secret_key` is missing/short/placeholder (e.g., matching `.env.example` placeholder `replace_with_32_byte_random_hex_before_production`), or `demo_mode` / seeding flags are enabled.
- In `.env.example`:
  - Sets `AUTH_REQUIRED=false`, `DEMO_MODE=true`, and a placeholder `JWT_SECRET_KEY=replace_with_32_byte_random_hex_before_production`. No explicit flags exist for `ALLOW_HEADER_ROLE_FALLBACK`, `ALLOW_DEMO_SEED`, or `AUTO_CREATE_TABLES`.

### 2.2 JWT & Session Verification Flaws (`security.py`, `auth.py`, `governance.py`)
- In `backend/app/core/security.py`:
  - `decode_access_token` splits into 3 segments and checks HMAC-SHA256 + `exp`, **but does not verify the decoded JWT header** (`alg == "HS256"` and `typ == "JWT"`). Accepting tokens solely based on payload HMAC without checking `"alg"` violates JWT hardening rules against header confusion.
  - Missing `iss` (issuer) / `aud` (audience) / `iat` / `nbf` sanity checks and non-empty `sub` / `role` claim checks.
  - PBKDF2-HMAC-SHA256 (`100_000` iterations, 16-byte random salt) in `hash_password` / `verify_password` is sound for local password hashing, though password complexity validation on user creation (`POST /api/v1/auth/users`) is minimal.
- In `backend/app/core/governance.py` and `backend/app/api/v1/auth.py`:
  - Neither `get_role_context` nor `GET /api/v1/auth/me` verifies the token subject (`sub`) against `ResearchUserORM` in the database (`is_active == True`, authoritative `user.role`). A deactivated user (`is_active=False`) or user whose role was downgraded keeps full JWT privileges until `exp` (default 480 minutes / 8 hours).
  - `GET /api/v1/auth/me` relies solely on `HTTPBearer` and `decode_access_token` without DB lookup of `is_active`.
  - `POST /api/v1/auth/users` generates user IDs via `f"USR-{normalized_email.split('@')[0].upper()[:12]}"`, which can collide across distinct domains (`alice@a.org` vs `alice@b.org` causing `IntegrityError` / 500) and records hardcoded `"Principal Researcher"` instead of the actual authenticated user in audit logs.

### 2.3 Authorization, Privilege Escalation & Unprotected Endpoints (F-09)
- **Default `"principal"` Escalation (`backend/app/core/governance.py:56`):**
  - When no valid Bearer token is provided and `settings.auth_required` is `False`, `get_role_context` executes:
    ```python
    resolved = (x_sdg_role or "principal").strip().lower()
    ```
  - Any anonymous request with no `Authorization` header and no `X-SDG-Role` header is silently elevated to **Principal Researcher (`principal`)** — the highest governance privilege (able to approve models/reports, create users, alter thresholds, recompute AAM).
- **Header Spoofing Without Explicit Dev Opt-In:**
  - `X-SDG-Role` is accepted whenever `auth_required` is `False`, regardless of `app_env`, with no dedicated `allow_header_role_fallback` guard and no prohibition in production.
- **17 `@router` Endpoints Bypass `get_role_context` Completely:**
  - Even when `AUTH_REQUIRED=true` is enabled, **17 out of 37 API endpoints** never depend on `get_role_context` or `require_roles` at all! Unauthenticated anonymous requests receive full 200 responses on:
    - `/api/v1/approvals` (`GET ""`)
    - `/api/v1/audit` (`GET /audit`), `/api/v1/audit/verify/{manifest_hash}` (`GET`)
    - `/api/v1/reports/{report_id}/manifest` (`GET`), `/api/v1/reports/{report_id}/export` (`GET`)
    - `/api/v1/aam/overview` (`GET`)
    - `/api/v1/data/bundle` (`GET`), `/api/v1/data/quality` (`GET`), `/api/v1/data/readiness` (`GET`), `/api/v1/data/vintages/diff` (`GET`)
    - `/api/v1/economics/analytics` (`GET`)
    - `/api/v1/regimes/timeline` (`GET`)
    - `/api/v1/predictions/sandbox/templates` (`GET`), `/api/v1/predictions/{horizon}/backtest` (`GET`), `/api/v1/predictions/{horizon}` (`GET`)
    - `/api/v1/warnings/thresholds` (`GET`)
    - `/api/v1/system/supabase-status` (`GET`)
- **Report IDOR / Unpublished Data Leakage (`audit_reports.py:136,141`):**
  - `GET /api/v1/reports` filters to `status == "PUBLISHED"` for `viewer`, **but** `GET /api/v1/reports/{report_id}/manifest` and `GET /api/v1/reports/{report_id}/export` do not depend on `get_role_context` and do not check `report.status == "PUBLISHED"` for `viewer` (or unauthenticated users), allowing direct enumeration/exfiltration of `DRAFT` and `IN_REVIEW` research reports.
- **Hardcoded Actor Spoofing in Audit Trails (`approval_service.py`, `experiments.py`, etc.):**
  - Audit logs record `"Principal Researcher"` / `"Research Analyst"` by role label rather than the authenticated user's identity (`user.full_name` / `user.email` / `user.id`), reducing governance non-repudiation.
- **CORS (`main.py`):**
  - `allow_headers=["*"]` with `allow_credentials=True` on wildcard headers should be tightened to explicit allowlisted headers (`Authorization`, `Content-Type`, `X-SDG-Role` in dev only if enabled).

### 2.4 Startup & Demo Seed Security (F-10)
- `backend/app/main.py:13-20` runs `Base.metadata.create_all(bind=engine)` and `seed_demo_data(db)` inside `lifespan` **unconditionally on every startup**, regardless of `app_env`.
- `backend/app/services/seed.py:21` seeds default accounts (`principal@sdg-dep.local`, `analyst@sdg-dep.local`, `viewer@sdg-dep.local`) with hardcoded fallback password `"SDG-DeP-Dev!2026"` whenever `ResearchUserORM` count is zero.
- `backend/tests/conftest.py:37` starts `TestClient(app)` as a context manager without disabling lifespan DB initialization, causing `app.main.lifespan` to open `SessionLocal()` against the local file DB (`sdg_dep_phase2.db`) rather than the test in-memory engine.

### 2.5 Frontend Session & Role-UI Gaps (`client.ts`, `usePlatformStore.ts`, `Header.tsx`)
- `frontend/src/stores/usePlatformStore.ts:58` sets initial `roleContext: 'principal'` instead of least-privilege `'viewer'`.
- `usePlatformStore.ts:92` `clearAuthSession()` clears `authToken` and `authUser` **without resetting `roleContext`** back to `'viewer'`, leaving elevated UI capabilities enabled after logout.
- `frontend/src/components/layout/Header.tsx:67-76` leaves the `X-SDG-Role` `<select>` interactive even when signed in via JWT (`authUser !== null`), unlike `SettingsPage.tsx:145` which properly disables it (`disabled={Boolean(authUser)}`).
- `frontend/src/services/api/client.ts:27-35`:
  - Always sends `X-SDG-Role` even when `authToken` is present.
  - Does not clear expired/invalid `authToken` / `authUser` on HTTP `401` responses, and does not attach structured status metadata so UI pages can distinguish `401 Unauthorized` (session expired / sign in required) from `403 Forbidden` (insufficient role permission).

---

## 3. Complete 38-Endpoint Classification & Permission Matrix

Prefix: `/api/v1` for all 37 `@router` endpoints; `/` for `/health`.

| # | Method & Full Path | Router File & Line | Current Auth/RBAC | Classification | Target Protection (BATCH 1) |
|---|---|---|---|---|---|
| 1 | `GET /health` | `main.py:42` | None | **Public** | Keep public (health check; expose minimal flags, no secrets/internal DB info) |
| 2 | `POST /api/v1/auth/login` | `auth.py:25` | None (credential check) | **Public** | Keep public (rate/audit-safe password login; checks `is_active` + PBKDF2 verify) |
| 3 | `GET /api/v1/auth/me` | `auth.py:62` | `HTTPBearer` + JWT decode only | **Authenticated (Any Role)** | Require valid active JWT + verify DB `ResearchUserORM.is_active == True` (return 401 if inactive/missing) |
| 4 | `POST /api/v1/auth/users` | `auth.py:80` | `require_roles("principal")` | **Administrative / Principal Only** | `require_roles("principal")` + unique collision-free ID + actor identity from principal |
| 5 | `GET /api/v1/dashboard/overview` | `dashboard.py:30` | `Depends(get_role_context)` (filters viewer models) | **Authenticated (Any Role)** | Require active context (`get_role_context`); keep viewer filtering (`APPROVED` models only) |
| 6 | `GET /api/v1/data/bundle` | `data_center.py:34` | **NONE** | **Authenticated (Any Role, Read-Only)** | Add `Depends(get_role_context)` |
| 7 | `GET /api/v1/data/quality` | `data_center.py:85` | **NONE** | **Authenticated (Any Role, Read-Only)** | Add `Depends(get_role_context)` |
| 8 | `POST /api/v1/data/events` | `data_center.py:104` | `require_roles("principal", "analyst")` | **Analyst or Principal (Mutating)** | Keep `require_roles("principal", "analyst")`; record real actor identity |
| 9 | `GET /api/v1/data/readiness` | `data_center.py:143` | **NONE** | **Authenticated (Any Role, Read-Only)** | Add `Depends(get_role_context)` |
| 10 | `GET /api/v1/data/vintages/diff` | `data_center.py:148` | **NONE** | **Authenticated (Any Role, Read-Only)** | Add `Depends(get_role_context)` |
| 11 | `POST /api/v1/data/vintages` | `data_center.py:153` | `require_roles("principal", "analyst")` | **Analyst or Principal (Mutating)** | Keep `require_roles("principal", "analyst")`; record real actor identity |
| 12 | `POST /api/v1/data/ingest` | `data_center.py:185` | `require_roles("principal", "analyst")` | **Analyst or Principal (Mutating)** | Keep `require_roles("principal", "analyst")`; record real actor identity |
| 13 | `GET /api/v1/economics/analytics` | `economics.py:11` | **NONE** | **Authenticated (Any Role, Read-Only)** | Add `Depends(get_role_context)` |
| 14 | `GET /api/v1/regimes/timeline` | `regimes.py:13` | **NONE** | **Authenticated (Any Role, Read-Only)** | Add `Depends(get_role_context)` |
| 15 | `POST /api/v1/regimes/recompute` | `regimes.py:30` | `require_roles("principal", "analyst")` | **Analyst or Principal (Mutating)** | Keep `require_roles("principal", "analyst")`; record real actor identity |
| 16 | `GET /api/v1/models` | `models_aam.py:39` | `Depends(get_role_context)` (viewer sees `APPROVED`) | **Authenticated (Role-Filtered Read)** | Keep `get_role_context` + viewer `APPROVED` isolation |
| 17 | `GET /api/v1/aam/overview` | `models_aam.py:50` | **NONE** | **Authenticated (Role-Filtered Read)** | Add `Depends(get_role_context)` + filter non-`APPROVED` models for `viewer` (consistent with `/models`) |
| 18 | `POST /api/v1/aam/recompute` | `models_aam.py:109` | `require_roles("principal", "analyst")` | **Analyst or Principal (Mutating)** | Keep `require_roles("principal", "analyst")`; record real actor identity |
| 19 | `GET /api/v1/predictions/sandbox/templates` | `predictions.py:39` | **NONE** | **Authenticated (Any Role, Read-Only)** | Add `Depends(get_role_context)` |
| 20 | `POST /api/v1/predictions/sandbox` | `predictions.py:44` | `require_roles("principal", "analyst")` | **Analyst or Principal (Compute/Audit)** | Keep `require_roles("principal", "analyst")` |
| 21 | `GET /api/v1/predictions/{horizon}/backtest` | `predictions.py:59` | **NONE** | **Authenticated (Any Role, Read-Only)** | Add `Depends(get_role_context)` |
| 22 | `POST /api/v1/predictions/run` | `predictions.py:65` | `require_roles("principal", "analyst")` | **Analyst or Principal (Mutating)** | Keep `require_roles("principal", "analyst")`; record real actor identity |
| 23 | `GET /api/v1/predictions/{horizon}` | `predictions.py:80` | **NONE** | **Authenticated (Any Role, Read-Only)** | Add `Depends(get_role_context)` |
| 24 | `GET /api/v1/warnings/thresholds` | `warnings.py:21` | **NONE** | **Authenticated (Any Role, Read-Only)** | Add `Depends(get_role_context)` |
| 25 | `POST /api/v1/warnings/thresholds` | `warnings.py:39` | `require_roles("principal", "analyst")` | **Analyst or Principal (Mutating)** | Keep `require_roles("principal", "analyst")` (note: threshold governance stays Analyst/Principal as currently defined unless Principal restricts later) |
| 26 | `GET /api/v1/experiments` | `experiments.py:30` | `require_roles("principal", "analyst")` | **Analyst or Principal (Read-Only Sandbox)** | Keep `require_roles("principal", "analyst")` (strict viewer isolation) |
| 27 | `POST /api/v1/experiments` | `experiments.py:39` | `require_roles("principal", "analyst")` | **Analyst or Principal (Mutating Sandbox)** | Keep `require_roles("principal", "analyst")`; record real actor identity |
| 28 | `POST /api/v1/experiments/{exp_id}/submit` | `experiments.py:75` | `require_roles("principal", "analyst")` | **Analyst or Principal (Workflow Submit)** | Keep `require_roles("principal", "analyst")` |
| 29 | `GET /api/v1/approvals` | `approvals.py:32` | **NONE** | **Authenticated (Governance Read)** | Add `Depends(get_role_context)` (preserves viewer read-only banner visibility in UI while enforcing auth when `AUTH_REQUIRED=true`; or restrict if Principal chooses) |
| 30 | `POST /api/v1/approvals/{request_id}/decide` | `approvals.py:38` | `get_role_context` + service check `principal` | **Principal Only (Governance Decision)** | Enforce `Depends(require_roles("principal"))` directly at router level + service check + real actor audit trail |
| 31 | `GET /api/v1/audit` | `audit_reports.py:23` | **NONE** | **Authenticated (Governance Read)** | Add `Depends(get_role_context)` (enforces JWT under `AUTH_REQUIRED=true`; consider `principal`/`analyst` vs `viewer` — note UI allows Audit viewer access cleanly, but requires valid session) |
| 32 | `GET /api/v1/audit/verify/{manifest_hash}` | `audit_reports.py:42` | **NONE** | **Authenticated (Governance Read)** | Add `Depends(get_role_context)` |
| 33 | `GET /api/v1/reports` | `audit_reports.py:60` | `Depends(get_role_context)` (viewer sees `PUBLISHED`) | **Authenticated (Role-Filtered Read)** | Keep `get_role_context` + viewer `PUBLISHED` isolation |
| 34 | `POST /api/v1/reports` | `audit_reports.py:86` | `require_roles("principal", "analyst")` | **Analyst or Principal (Mutating)** | Keep `require_roles("principal", "analyst")` |
| 35 | `POST /api/v1/reports/{report_id}/submit` | `audit_reports.py:114` | `require_roles("principal", "analyst")` | **Analyst or Principal (Workflow Submit)** | Keep `require_roles("principal", "analyst")` |
| 36 | `GET /api/v1/reports/{report_id}/manifest` | `audit_reports.py:136` | **NONE** | **Authenticated (Role-Filtered Read)** | Add `Depends(get_role_context)` + enforce `status == "PUBLISHED"` check when `role == "viewer"` (return 403/404 if unpublished!) |
| 37 | `GET /api/v1/reports/{report_id}/export` | `audit_reports.py:141` | **NONE** | **Authenticated (Role-Filtered Read)** | Add `Depends(get_role_context)` + enforce `status == "PUBLISHED"` check when `role == "viewer"` (return 403/404 if unpublished!) |
| 38 | `GET /api/v1/system/supabase-status` | `system.py:8` | **NONE** | **Administrative / Principal Only** (or Authenticated Operational) | Enforce `Depends(require_roles("principal", "analyst"))` (or `principal` only; prevents unauthenticated infra/env leakage in production) |

> **Governance Decision Note for Principal Researcher:**  
> Endpoints `#29` (`GET /approvals`), `#31` (`GET /audit`), `#32` (`GET /audit/verify/{manifest_hash}`), and `#38` (`GET /system/supabase-status`):
> - Default plan protects `#29`, `#31`, `#32` with `Depends(get_role_context)` (so authenticated `viewer` can read published audit/approval status, matching `ApprovalCenterPage.tsx` `readOnlyNotice`), and protects `#38` with `require_roles("principal", "analyst")`.
> - If you prefer restricting `/audit` or `/approvals` GET strictly to `("principal", "analyst")`, confirm before Phase 3.

---

## 4. Per-File Detailed Remediation Design (10-Point Specification)

### File 1: `backend/app/core/config.py`
1. **Specific Issue:** Insecure defaults (`auth_required=False`, random per-boot `jwt_secret_key`), no distinction between environments for dev conveniences, and no fail-fast startup validation.
2. **Root Cause:** `Settings` treats all `app_env` modes identically and hides missing secrets behind `secrets.token_hex(32)`.
3. **Proposed Change:**
   - Add explicit boolean configuration controls:
     - `allow_header_role_fallback: bool = True` (only permitted in non-production dev/test; must be `False` in `production` / `staging`).
     - `allow_demo_seed: bool = False` (or `True` only when explicitly enabled in non-production; never allowed in `production`).
     - `auto_create_tables: bool = False` (or dev-only opt-in; production uses Alembic migrations).
     - `jwt_issuer: str = "sdg-dep-api"` and `jwt_audience: str = "sdg-dep-client"`.
     - `cors_allowed_headers: str = "Authorization,Content-Type,X-SDG-Role"`.
   - Keep `auth_required` default safe when `app_env in {"production", "staging"}` and implement a startup validator (`validate_runtime_security()` / Pydantic `@model_validator`) that fails fast (`RuntimeError` / `ValueError`) in `production`/`staging` if:
     - `auth_required` is `False`;
     - `allow_header_role_fallback` is `True`;
     - `allow_demo_seed` or `demo_mode` or `auto_create_tables` is `True`;
     - `jwt_secret_key` is missing, `< 32` chars, or matches known placeholders (`replace_with_...`, `changeme`, etc.).
   - In local development/test only: if `JWT_SECRET_KEY` is unset, require explicit non-production mode (`app_env in {"development", "test"}`) rather than silently pretending production is secure, and emit a structured non-secret startup warning (never printing the key itself).
4. **API Contract Impact:** None on endpoint paths/schemas. Misconfigured production instances refuse to boot cleanly (fail-fast).
5. **Frontend Impact:** None directly; `/health` continues returning JSON status.
6. **Existing Users / Data Impact:** Zero DB mutations. Existing local dev `.env` should set `JWT_SECRET_KEY` explicitly if tokens must persist across restarts.
7. **Required Tests:** Unit tests verifying `validate_runtime_security()` raises in `app_env="production"` for `auth_required=False`, weak/placeholder `jwt_secret_key`, `allow_demo_seed=True`, `allow_header_role_fallback=True`, `auto_create_tables=True`, and succeeds with valid config.
8. **Compatibility Risks:** Existing tests run with default `app_env="development"`; if any test starts `app` under `production`, it must supply valid config.
9. **Rollback Steps:** Restore previous `Settings` fields via `git checkout -- backend/app/core/config.py` (never without Principal Researcher review).

---

### File 2: `backend/app/core/security.py`
1. **Specific Issue:** `decode_access_token` does not validate JWT header (`alg == "HS256"`, `typ == "JWT"`), does not validate `iss`/`aud`/`sub`/`role` integrity, and has no DB/token-revocation awareness helper.
2. **Root Cause:** Minimal custom HS256 decoder checked segment count, signature, and `exp` only.
3. **Proposed Change:**
   - Include `"typ": "JWT"`, `"alg": "HS256"` in header and `"iss"`, `"aud"` in `create_access_token`.
   - In `decode_access_token`:
     - Enforce exact `header.get("alg") == "HS256"` and `header.get("typ") in {None, "JWT"}` (reject `"none"`, `"RS256"`, etc.).
     - Verify `iss == settings.jwt_issuer` and `aud == settings.jwt_audience` (with backward-compatible handling documented if needed — since tokens are ephemeral in memory/dev, enforce cleanly on newly issued tokens).
     - Validate `exp` is numeric and not expired, `nbf` (if present) is numeric and `<= now`, `sub` is non-empty string, and `role` is in `{"principal", "analyst", "viewer"}`.
   - Never log tokens, secrets, or password hashes.
4. **API Contract Impact:** `POST /api/v1/auth/login` still returns `{ accessToken, tokenType: "bearer", expiresInSeconds, user }`.
5. **Frontend Impact:** Transparent (`accessToken` format remains standard HS256 JWT).
6. **Existing Users / Data Impact:** Any previously issued pre-BATCH-1 JWTs lacking `iss`/`aud` will require re-login (expected on security upgrade). No password hashes touched.
7. **Required Tests:** Reject `alg="none"` forged tokens, mismatched `iss`/`aud`, invalid `role` claim, missing `sub`, expired `exp`, future `nbf`, and tampered signature.
8. **Compatibility Risks:** Old pre-upgrade tokens become invalid immediately (intentional).
9. **Rollback Steps:** Revert `security.py` edits if needed.

---

### File 3: `backend/app/core/governance.py`
1. **Specific Issue:**
   - Line 56 defaults unauthenticated requests without `X-SDG-Role` to `"principal"` (Critical Privilege Escalation).
   - Accepts `X-SDG-Role` without checking `settings.allow_header_role_fallback` or `app_env`.
   - Does not load `ResearchUserORM` from DB to check `is_active` and authoritative `role` when validating a Bearer token.
   - Exposes only `role: RoleType`, making it harder for services/routers to log real actor identity (`user.full_name` / `user.email`) cleanly without extra boilerplate.
2. **Root Cause:** Convenience prototype fallback defaulted to `principal` and trusted JWT payload without re-checking user active status in DB.
3. **Proposed Change:**
   - Introduce `AuthPrincipal` (or `ActorContext` dataclass with `user_id`, `email`, `full_name`, `role`, `auth_method`) while keeping `get_role_context(...) -> RoleType` signature **100% compatible** with existing `role: RoleType = Depends(get_role_context)` callers!
   - Add `get_actor_context(db: Session = Depends(get_db), authorization: str | None = Header(default=None), x_sdg_role: str | None = Header(default=None)) -> ActorContext`:
     - If `authorization` is present: must start with `"Bearer "`, decode JWT, query `ResearchUserORM` by `email == payload["sub"]` (or `id`), verify `user is not None` and `user.is_active is True`, and use authoritative `user.role` (and reject with `401` if user missing, inactive, or role invalid).
     - If no `authorization` header:
       - If `settings.auth_required` or `settings.app_env.lower() in {"production", "staging"}` or `not settings.allow_header_role_fallback`: raise `HTTPException(401)`.
       - Otherwise (explicit non-production dev/test fallback only): resolve `(x_sdg_role or "viewer").strip().lower()` — **never `"principal"` by default!** Default least-privilege is `"viewer"`. Reject invalid role values with `400`.
   - Have `get_role_context` and `require_roles` delegate to `get_actor_context`.
   - Ensure `require_roles(*allowed)` emits explicit `403 Forbidden` when role is insufficient, and `401 Unauthorized` propagates untouched when unauthenticated.
4. **API Contract Impact:**
   - Unauthenticated requests with no `X-SDG-Role` and `AUTH_REQUIRED=false` now resolve as `"viewer"` instead of `"principal"` (mutations return `403`, only `APPROVED` models & `PUBLISHED` reports visible).
   - Unauthenticated requests under `AUTH_REQUIRED=true` or `production` return `401` across all protected routes.
   - All existing `Depends(get_role_context)` / `Depends(require_roles(...))` contracts remain intact.
5. **Frontend Impact:** Frontend must handle `viewer` default before login (cannot trigger analyst/principal mutations until signed in or explicitly switching role in dev mode).
6. **Existing Users / Data Impact:** Zero table changes. Deactivated users (`is_active=False`) are now blocked immediately even with an unexpired token.
7. **Required Tests:**
   - No headers + `auth_required=False` -> resolves as `"viewer"`, blocks `POST` (`403`) and `GET /experiments` (`403`).
   - `X-SDG-Role: principal` rejected (`401`) when `auth_required=True` OR `allow_header_role_fallback=False` OR `app_env="production"`.
   - Valid JWT for deactivated user (`is_active=False`) rejected with `401`.
   - Valid JWT checks authoritative DB `role` even if role was changed since token issuance.
8. **Compatibility Risks:** Any existing test calling `POST` endpoints without `X-SDG-Role` or JWT will now get `403` (verified `test_phase4_auth_and_ingestion.py` and `test_governance_and_api.py` already send `X-SDG-Role` or JWT on mutations; `GET /audit` etc. worked as viewer/any). Will verify every test explicitly.
9. **Rollback Steps:** Revert `governance.py`.

---

### File 4: `backend/app/main.py` & File 5: `backend/app/services/seed.py`
1. **Specific Issue:**
   - `main.py` unconditionally runs `Base.metadata.create_all(bind=engine)` and `seed_demo_data(db)` in `lifespan`.
   - `seed.py` uses hardcoded fallback password `"SDG-DeP-Dev!2026"` and seeds demo research users automatically if `ResearchUserORM.count() == 0`.
   - `main.py` CORS uses `allow_headers=["*"]`.
2. **Root Cause:** Phase 2 rapid prototype bootstrap left directly in application startup path.
3. **Proposed Change (`main.py`):**
   - Run `validate_runtime_security(settings)` at the start of `lifespan` (fail fast in production/staging if misconfigured).
   - Gate `Base.metadata.create_all(bind=engine)` behind `settings.auto_create_tables and settings.app_env.lower() in {"development", "test"}`.
   - Gate `seed_demo_data(db)` behind `settings.allow_demo_seed and settings.demo_mode and settings.app_env.lower() in {"development", "test"}` — **never** run automatically in `production`/`staging`, and skip automatically when `app_env == "test"` (so `conftest.py` keeps full control over its in-memory DB fixture without touching `sdg_dep_phase2.db`!).
   - Replace `allow_headers=["*"]` with explicit allowlisted headers from `settings.cors_allowed_headers`.
4. **Proposed Change (`seed.py`):**
   - Guard `seed_demo_data(db)` at function entry as defense-in-depth: refuse to execute if `settings.app_env.lower() in {"production", "staging"}` unless an explicit CLI-only guard allows it, and require `DEV_RESEARCH_PASSWORD` environment variable in non-test dev usage (or allow deterministic test password only when passed explicitly / `app_env == "test"`), removing silent injection of default accounts in production. Never log passwords.
   - Keep an explicit standalone developer CLI/script entrypoint (`python -m app.services.seed`) so local demo initialization remains intentional rather than implicit on HTTP server boot.
5. **API Contract Impact:** `GET /health` continues returning `{ status, demoMode, authRequired, environment }`.
6. **Frontend Impact:** None when running explicit dev seed; prevents phantom demo data on clean production DBs.
7. **Existing Users / Data Impact:** Preserves all existing DB files and rows (`ResearchUserORM`, observations, etc.); never overwrites or resets passwords of existing accounts.
8. **Required Tests:** Test that startup fails fast in production when `allow_demo_seed=True` or `auto_create_tables=True`, and test that `seed_demo_data` raises/refuses execution when `app_env="production"`.
9. **Compatibility Risks:** Local developer starting backend on a brand-new empty SQLite DB must either set `ALLOW_DEMO_SEED=true` + `AUTO_CREATE_TABLES=true` in `.env` (for dev) or run Alembic + explicit seed CLI. Document clearly in `.env.example`!
10. **Rollback Steps:** Revert `main.py` / `seed.py`.

---

### File 6: `backend/app/api/v1/auth.py`
1. **Specific Issue:**
   - `GET /api/v1/auth/me` validates JWT signature only, without verifying `ResearchUserORM.is_active` in DB.
   - `POST /api/v1/auth/users` builds `id` from email local-part (`email.split('@')[0]`), risking ID collisions across domains; hardcodes audit actor `"Principal Researcher"`.
2. **Root Cause:** Early auth endpoint prototype didn't integrate DB user state into token resolution.
3. **Proposed Change:**
   - Update `GET /api/v1/auth/me` to verify user existence and `is_active == True` in DB (via shared `get_actor_context` / DB lookup, requiring real Bearer JWT even when `AUTH_REQUIRED=false`), returning authoritative user metadata from DB (`id`, `email`, `fullName`, `role`, `isActive`).
   - Update `POST /api/v1/auth/users`:
     - Use collision-free ID generation (e.g. `f"USR-{uuid4().hex[:8].upper()}"`).
     - Validate non-empty password length (`>= 10` chars) and valid email normalization.
     - Log the actual authenticated principal actor identity in `record_audit_event`.
   - Audit failed login attempts safely without logging passwords or hashes.
4. **API Contract Impact:** Same paths/methods/DTO shapes for `/login`, `/me`, `/users`.
5. **Frontend Impact:** `SettingsPage.tsx` login/session check continues working identically; deactivated users receive `401` on `/me`.
6. **Existing Users / Data Impact:** Existing user IDs/passwords remain untouched.
7. **Required Tests:** Deactivated user blocked at `/login` and `/me`; `/users` creates accounts with distinct email local-parts cleanly (`a@domain1.com` + `a@domain2.com`).
8. **Compatibility Risks:** Low; `/me` still requires Bearer token as documented.
9. **Rollback Steps:** Revert `auth.py`.

---

### Files 7–11: API Router Hardening (`approvals.py`, `approval_service.py`, `audit_reports.py`, `models_aam.py`, `data_center.py`, `dashboard.py`, `economics.py`, `regimes.py`, `predictions.py`, `warnings.py`, `system.py`)

#### Group A — `backend/app/api/v1/approvals.py` & `backend/app/services/approval_service.py`
1. **Specific Issue:** `GET /api/v1/approvals` has no `Depends(get_role_context)`; `POST /{request_id}/decide` delegates `"principal"` check to service rather than router dependency and hardcodes `"Principal Researcher"` in audit logs.
2. **Root Cause:** Omitted auth dependency on read endpoint and relied on role string instead of actor identity.
3. **Proposed Change:**
   - Add `role: RoleType = Depends(get_role_context)` to `GET /api/v1/approvals`.
   - Use `actor: ActorContext = Depends(require_actor_roles("principal"))` (or `require_roles("principal")`) on `POST /{request_id}/decide` AND keep service-layer guard as defense-in-depth; pass real `actor.full_name` (`actor.email`) to `process_approval_decision` for `reviewed_by` and `record_audit_event`.
4. **API/Frontend/Data Impact:** Request/response JSON schemas unchanged; `AUTH_REQUIRED=true` blocks unauthenticated reads on `/approvals`; analyst/viewer blocked with `403` at router boundary.
5. **Tests:** Test unauthenticated `GET /approvals` returns `401` under `auth_required=True`; `POST /decide` returns `403` for `viewer`/`analyst` and records real actor name for `principal`.

#### Group B — `backend/app/api/v1/audit_reports.py`
1. **Specific Issue:** `GET /audit`, `GET /audit/verify/{manifest_hash}`, `GET /reports/{report_id}/manifest`, and `GET /reports/{report_id}/export` completely lack `Depends(get_role_context)`. Furthermore, `viewer` can bypass `GET /reports` filtering by directly requesting `/reports/{draft_id}/manifest` or `/export` (IDOR).
2. **Root Cause:** Only `GET /reports` checked `role == "viewer"`.
3. **Proposed Change:**
   - Add `Depends(get_role_context)` to `GET /audit`, `GET /audit/verify/{manifest_hash}`, `GET /reports/{report_id}/manifest`, and `GET /reports/{report_id}/export`.
   - In `/reports/{report_id}/manifest` and `/reports/{report_id}/export`: if `role == "viewer"` and `report.status != "PUBLISHED"`, raise `HTTPException(status_code=403, detail="Viewers may only access PUBLISHED research reports.")`.
   - Record real actor identity on report creation and submission (`actor.full_name`).
4. **API/Frontend/Data Impact:** Preserves schemas; stops draft/internal report leakage to `viewer` and enforces `AUTH_REQUIRED` on all audit/report routes.
5. **Tests:** Viewer requesting `DRAFT`/`IN_REVIEW` report `/manifest` or `/export` returns `403`; `PUBLISHED` returns `200`; unauthenticated returns `401` when `auth_required=True`.

#### Group C — `backend/app/api/v1/models_aam.py`
1. **Specific Issue:** `GET /api/v1/aam/overview` has no `Depends(get_role_context)` and exposes non-approved (`EXPERIMENTAL`/`CANDIDATE`) models inside its `"models"` payload even to `viewer` or unauthenticated callers!
2. **Root Cause:** Auth dependency and viewer filter were applied to `GET /models` only, not `GET /aam/overview`.
3. **Proposed Change:**
   - Add `role: RoleType = Depends(get_role_context)` to `GET /aam/overview`.
   - Apply the same `if role == "viewer": model_rows = [m for m in model_rows if m.status == "APPROVED"]` filter inside `get_aam_overview`.
   - Record real actor identity in `POST /aam/recompute` audit event.
4. **API/Frontend/Data Impact:** Same response schema; consistent `viewer` isolation across `/models`, `/dashboard/overview`, and `/aam/overview`.
5. **Tests:** Unauthenticated `GET /aam/overview` returns `401` under `auth_required=True`; `viewer` only receives `APPROVED` models in `/aam/overview`.

#### Group D — `backend/app/api/v1/data_center.py`, `economics.py`, `regimes.py`, `predictions.py`, `warnings.py`, `system.py`
1. **Specific Issue:** 11 `GET` endpoints omit `Depends(get_role_context)` (`data/bundle`, `data/quality`, `data/readiness`, `data/vintages/diff`, `economics/analytics`, `regimes/timeline`, `predictions/sandbox/templates`, `predictions/{horizon}/backtest`, `predictions/{horizon}`, `warnings/thresholds`, `system/supabase-status`), bypassing `AUTH_REQUIRED=true` completely.
2. **Root Cause:** `GET` endpoints were omitted when `AUTH_REQUIRED` / `get_role_context` was introduced in Phase 4.
3. **Proposed Change:**
   - Add `Depends(get_role_context)` to all 10 domain `GET` endpoints above.
   - Protect `GET /api/v1/system/supabase-status` with `Depends(require_roles("principal", "analyst"))` (administrative/operational metadata should not be exposed to unauthenticated or read-only viewer accounts).
   - Record real actor identity (`actor.full_name`) in `POST` audit events across `data_center.py`, `regimes.py`, `models_aam.py`, `predictions.py`, `warnings.py`, `experiments.py`.
4. **API/Frontend/Data Impact:** Zero schema breaks. Note: `System`/Settings check on Supabase status in frontend will succeed for `principal`/`analyst` and handle `403` cleanly for `viewer`.
5. **Tests:** Parameterized security matrix test iterating over ALL 36 protected endpoints confirming `401` when unauthenticated under `auth_required=True`, and verifying role matrix (`viewer` vs `analyst` vs `principal`).

---

### File 12: `.env.example`
1. **Specific Issue:** Missing explicit documentation/flags for `ALLOW_HEADER_ROLE_FALLBACK`, `ALLOW_DEMO_SEED`, `AUTO_CREATE_TABLES`, `JWT_ISSUER`, `JWT_AUDIENCE`, `CORS_ALLOWED_HEADERS`, and safe production guidance.
2. **Proposed Change:** Document safe development vs production configuration values with clear warnings never to commit real secrets or enable fallback/seed flags in production.
3. **Compatibility / Rollback:** Documentation/template only; zero runtime break.

---

### File 13: Frontend Integration (`usePlatformStore.ts`, `client.ts`, `Header.tsx`, `SettingsPage.tsx`, `ApprovalCenterPage.tsx`)
1. **Specific Issue:**
   - `usePlatformStore.ts:58`: defaults `roleContext` to `'principal'` instead of `'viewer'`.
   - `usePlatformStore.ts:92`: `clearAuthSession()` does not reset `roleContext` to `'viewer'`.
   - `Header.tsx:67-76`: header role switcher `<select>` stays enabled even when signed in via JWT (`authUser !== null`), misleading the user into thinking role switching overrides JWT.
   - `client.ts`: sends `X-SDG-Role` even alongside a Bearer JWT, and does not clear stale session or raise structured HTTP status errors on `401`/`403`.
2. **Root Cause:** Phase 2/3 UI defaulted to `principal` for demo exploration, and Phase 4 JWT auth only updated `SettingsPage.tsx` without updating `Header.tsx`, `usePlatformStore.ts`, or `client.ts`.
3. **Proposed Change:**
   - `usePlatformStore.ts`: default `roleContext` to `'viewer'`; update `clearAuthSession()` to reset `{ authToken: null, authUser: null, roleContext: 'viewer' }`.
   - `client.ts`:
     - Introduce `ApiError` subclass of `Error` preserving `status` (`401`, `403`, etc.) and `detail`.
     - Only include `X-SDG-Role` when `authToken` is null (in unauthenticated dev mode); when `authToken` is present, send `Authorization: Bearer ...` only.
     - On HTTP `401`, automatically call `usePlatformStore.getState().clearAuthSession()` when a token was attached, so expired/revoked sessions fail cleanly and UI prompts re-authentication.
   - `Header.tsx`: disable/lock the role switcher when `Boolean(authUser)` (matching `SettingsPage.tsx`), and show active JWT badge/indicator clearly.
   - Verify `npm run build` / `npx tsc -b --noEmit`.
4. **API/Data Impact:** None.
5. **Compatibility Risks:** In local mock/dev mode, users landing on the app initially see `'viewer'` mode (safe least privilege) and can either sign in via `/settings` JWT login or use the Header role selector when dev fallback is enabled on the backend.
6. **Rollback Steps:** Revert frontend changes.

---

### File 14: Test Suite (`backend/tests/conftest.py` + new `backend/tests/test_security_hardening.py`)
1. **Justification for New File:** Adding a dedicated `backend/tests/test_security_hardening.py` keeps security & RBAC regression assertions cleanly separated from Phase 4 ingestion tests without modifying unrelated test logic.
2. **Proposed Changes:**
   - Update `conftest.py` (`app_env="test"`, explicit `allow_header_role_fallback=True` for legacy role-header tests while preserving isolated in-memory SQLite, and clean `monkeypatch`/fixture restoration so tests never mutate production or touch `sdg_dep_phase2.db` via lifespan).
   - Add comprehensive tests in `test_security_hardening.py`:
     1. Default role resolution without headers resolves to `"viewer"`, never `"principal"`.
     2. Production fail-fast validation errors (`auth_required=False`, weak/placeholder `jwt_secret_key`, `allow_header_role_fallback=True`, `allow_demo_seed=True`, `auto_create_tables=True`).
     3. `seed_demo_data` refuses execution under `app_env="production"`.
     4. JWT header `alg="none"` / non-HS256 / invalid `iss` / invalid `aud` / expired `exp` / deactivated user (`is_active=False`) all rejected with `401`.
     5. Complete endpoint sweep under `AUTH_REQUIRED=true`: every protected endpoint returns `401` without credentials (including all 17 previously unprotected endpoints: `/approvals`, `/audit`, `/audit/verify/...`, `/aam/overview`, `/reports/{id}/manifest`, `/reports/{id}/export`, `/data/*`, `/economics/analytics`, `/regimes/timeline`, `/predictions/*`, `/warnings/thresholds`, `/system/supabase-status`).
     6. Viewer isolation tests: viewer returns `403` on `/reports/{draft_id}/manifest` and `/reports/{draft_id}/export`, `403` on `/experiments`, `403` on `/system/supabase-status`, and receives only `APPROVED` models in `/aam/overview`, `/models`, `/dashboard/overview`.
     7. Analyst vs Principal boundary: analyst returns `403` on `POST /approvals/{id}/decide` and `POST /auth/users`; principal succeeds and audit log records real authenticated `full_name`.
     8. `X-SDG-Role` header spoofing returns `401` whenever `AUTH_REQUIRED=true` or `allow_header_role_fallback=false` or `app_env="production"`.

---

## 5. Execution & Verification Order (Pending Approval)

Upon Principal Researcher approval of this plan, implementation (Section 7) will proceed strictly in this sequence:
1. Harden `config.py`, `security.py`, `governance.py`, `.env.example`.
2. Harden `main.py` & `seed.py` startup/seed containment.
3. Harden `auth.py` and all 12 domain API routers + `approval_service.py` to enforce RBAC across all 38 endpoints and real actor identity in audit logs.
4. Update frontend store/API client/Header role containment.
5. Update `conftest.py` and add `test_security_hardening.py`; run `pytest -v`, `tsc -b --noEmit`, and `npm run build` (using local tools, no commit, no push, no DB migration on real DB).
6. Produce `docs/reports/security-hardening-report.md` summarizing implemented changes and observed test outputs.

**STOPPING HERE:** Implementation will NOT begin until the Principal Researcher explicitly approves this plan.
