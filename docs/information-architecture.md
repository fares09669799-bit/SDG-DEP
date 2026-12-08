# SDG-DeP — Information Architecture (`docs/information-architecture.md`)

## 1. Navigation Groups & Required Routes
1. **Overview**
   - `/dashboard` — Main Research Dashboard
2. **Data & Quality**
   - `/data` — Data Intelligence Center (Sources, Provenance, Datasets, Epistemic Classifications, Confirmed Events)
   - `/data/quality` — Data Quality Dashboard (Completeness, Staleness, Anomalies, Vintage Diff, Model Readiness)
3. **Economic & Regime Analysis**
   - `/regimes` — Economic Regime Detection (Current state, Transition Probabilities, Shaded Timeline, Model Fit)
4. **AI Modeling & AAM**
   - `/aam` — AAM Control Center (Approved Pool, Dynamic Weights, Disagreement, Decision History, Fallback Events)
   - `/aam/registry` — AI Model Registry (Approved / Candidate / Experimental / Archived Model Cards & Eligibility)
   - `/training` — Training & Experiments (Isolated Experimental Workspace — Non-Production)
5. **Forecasting, Early Warning & Reports**
   - `/predictions` — Prediction Center (`7d`, `30d`, `90d`, `6–12m exploratory`, Uncertainty Intervals, Model Contributions, Warning Status)
   - `/reports` — Research Reports (Structured Reports, Frozen Snapshots, Reproducibility Manifests)
6. **Governance & System**
   - `/approvals` — Approval Center (Human Governance Gate for Models, Thresholds, AAM Policy, Reports)
   - `/audit` — Audit Center (Immutable Audit Log & Reproducibility Verification)
   - `/settings` — User & Platform Settings (AR RTL / EN LTR, Theme, Role View Context, Preferences)

## 2. Anti-Duplication & Isolation Principles
- **Single Source of Truth:** Deep data inspection lives in `/data` and `/data/quality`; `/dashboard` provides executive research summaries and deep links.
- **Sandbox Isolation:** `/training` and exploratory scenarios carry explicit `NON-PRODUCTION` markers and never mutate `/aam` or `/predictions` production outputs without passing `/approvals`.
