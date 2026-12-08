# SDG-DeP Frontend (Phase 1)

Phase 1 Research Intelligence Frontend for **SDG-DeP** (*Sudanese Pound Devaluation Predictor*).

## Phase 1 Boundaries
- Strictly frontend-only (`React + TypeScript Strict + Vite + Tailwind CSS + Recharts + Zustand + TanStack Query + i18next`).
- All numeric figures, forecasts, and series are labeled `DEMO` and served from `src/services/mock/`.
- Backend API integration (`src/services/api/client.ts`) is intentionally disconnected until Phase 2.
- No fake authentication; role previewing (`Principal Researcher`, `Research Analyst`, `Read-only Viewer`) is for UX verification only.

## Development (Windows / Linux / Android Termux)
```bash
cd frontend
npm install
npm run typecheck
npm run build
npm run dev
```
