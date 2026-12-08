# SDG-DeP Frontend (Phases 1–7)

Bilingual (`AR RTL` / `EN LTR`) Research Intelligence Frontend for **SDG-DeP** (*Sudanese Pound Devaluation Predictor*).

## Implemented Routes
- `/dashboard` — Main Research Dashboard
- `/data` — Data Intelligence Center (Sources, Vintages, Epistemic Ledger, CSV Ingestion)
- `/data/quality` — Data Quality Dashboard & Vintage Diff Inspector
- `/economics` — Economic Intelligence (Spreads, Volatility, Correlation, Events)
- `/regimes` — Economic Regime Detection
- `/aam` & `/aam/registry` — Governed AAM Control Center & Model Registry
- `/predictions` — Multi-Horizon Forecasting, Scenario Sandbox, Backtest Replay & Threshold Registry
- `/training` — Isolated Experimental Sandbox
- `/approvals` — Human Approval Center (Principal Researcher Gate)
- `/audit` — Immutable Audit & Reproducibility Verification
- `/reports` — Research Reports & Markdown/LaTeX/JSON Manifest Export
- `/settings` — RTL/LTR, Theme, JWT Session Sign-In & Supabase Project Alignment

## Development (Windows / Linux / Android Termux)
```bash
cd frontend
npm install
npm run typecheck
npm run build
npm run dev
```
