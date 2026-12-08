# SDG-DeP — Supabase Multi-Schema Alignment (`docs/supabase-schema-alignment.md`)

## 1. Inspected Supabase Project (`ridgevvxlgtequajttjx`)
The Supabase PostgreSQL 17 instance (`SDG-DeP`, `eu-west-1`) defines six domain schemas with RLS and zero security advisor lints:

| Supabase Schema | Core Tables | Local Phase 4 FastAPI Equivalent |
| :--- | :--- | :--- |
| `ingestion` | `data_sources` (`CBOS`, `WORLD_BANK_RTFX`, `WORLD_BANK_PINK_SHEET`, `DUKASCOPY`, `BINANCE_P2P`, `SUDAEXCH`, `OTHER_SOURCE`), `ingestion_runs`, `staged_source_rows` | `data_sources` + `POST /api/v1/data/ingest` (CSV/JSON batch ingestion) |
| `market` | `exchange_rate_observations` (`data_status`, `quality_status`, `source_trust_level`, `source_revision`), `rate_series` | `data_series_points` (`epistemic`: `observed / estimated / derived / revised`, `vintage_id`) |
| `quality` | `dataset_versions`, `data_quality_checks`, `data_quality_issues`, `reviewed_records` | `dataset_versions`, `data_quality_metrics`, `GET /api/v1/data/vintages/diff`, `GET /api/v1/data/readiness` |
| `ml` | `model_versions`, `fusion_weight_profiles`, `fusion_weights`, `forecast_runs`, `predictions`, `regime_states` | `model_registry`, `aam_weights`, `aam_decisions`, `forecast_horizon_summaries`, `forecast_series_points`, `regime_timeline` |
| `platform` | `users`, `roles` (`admin`, `analyst`, `viewer`), `audit_logs`, `alerts` | `research_users`, `audit_events`, `approval_requests`, `POST /api/v1/auth/login` |
| `economy` | `economic_events`, `macro_indicators`, `macro_observations` | Event notes in `data_series_points` & `regime_timeline` |

## 2. Migration & Security Principles Applied
- **Alembic Migrations (`backend/alembic/`):** Configured with `render_as_batch=True` so migrations execute identically on local SQLite (Termux-compatible) and remote PostgreSQL/Supabase (`DATABASE_URL`).
- **Supabase RLS & Security Rules:** Never expose `service_role` keys in client environments (`VITE_*`). Public/client integrations use `SUPABASE_URL` + `SUPABASE_PUBLISHABLE_KEY` only, and all tables in exposed schemas require RLS policies per `supabase-postgres-best-practices`.
