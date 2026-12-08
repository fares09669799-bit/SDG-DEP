# SDG-DeP — AAM & Model Governance Rules (`docs/aam-governance.md`)

## 1. Core Governance Mandate
The **Adaptive Aggregation Mechanism (AAM)** is strictly governed as an inference-time ensemble controller:

1. **Approved Pool Only:** AAM may select **only** models whose governance status is `APPROVED` in the AI Model Registry (`/aam/registry`). Models in `DRAFT`, `EXPERIMENTAL`, `PENDING_APPROVAL`, `SUSPENDED`, or `ARCHIVED` states MUST NEVER be selected or weighted by AAM.
2. **No Autonomous Production Approval:** Neither AAM nor any automated training/evaluation pipeline may approve, promote, or deploy a new model version to production independently. All promotions require explicit human sign-off by the **Principal Researcher** via the Approval Center (`/approvals`).
3. **Bounded Weight Adaptation:** During inference, AAM may dynamically adjust weights across approved models **strictly within documented lower and upper bounds** (`[min_weight, max_weight]`, sum = 1.0) configured under an approved AAM Policy Version.
4. **Regime-Aware Conditioning:** Weight adjustments may condition on the active Economic Regime (`/regimes`) and verified Data Readiness (`/data/quality`), provided all conditioning rules are documented and versioned.

## 2. Transparency, Disagreement & Fallback Rules
- **Ensemble Weight Visualization:** Every inference run must expose exact model weights, active bounds, and weighted contribution per model.
- **Model Disagreement Monitoring:** AAM must compute and surface a Model Disagreement / Dispersion metric across approved models. High disagreement triggers an explicit research warning.
- **Fallback Behavior:** If fewer than two approved models meet data readiness requirements or an aggregation constraint is violated, AAM transitions to a documented **Fallback Mode** (e.g., designated reference champion model or equal-weight safe fallback) and logs a **Fallback Event** in the Decision History and Audit Center (`/audit`).
- **Decision Explanations & Reproducibility:** Every AAM decision must attach human-readable rationale, `Data Vintage ID`, `Approved Pool Snapshot`, `Weight Bounds Config`, and `Reproducibility Manifest Hash`.

## 3. Separation of Duties
- **Research Analyst:** Runs isolated experiments (`/training`), proposes candidate models or threshold updates, inspects AAM weights and disagreement, and submits formal requests to `/approvals`.
- **Principal Researcher:** Reviews evidence packages, completes mandatory governance checklists, approves/rejects/returns models and AAM policy bounds, and may suspend underperforming production models.
- **Read-only Viewer:** Views approved outputs and summaries only; never accesses experimental training queues or governance mutation controls.
