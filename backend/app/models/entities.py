from sqlalchemy import Boolean, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class DataSeriesPointORM(Base):
    __tablename__ = "data_series_points"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    date: Mapped[str] = mapped_column(String(32), index=True)
    official_rate: Mapped[float] = mapped_column(Float)
    parallel_rate: Mapped[float] = mapped_column(Float)
    spread_pct: Mapped[float] = mapped_column(Float)
    epistemic: Mapped[str] = mapped_column(String(24))  # observed | estimated | derived | revised
    vintage_id: Mapped[str] = mapped_column(String(64), index=True)
    event_note: Mapped[str | None] = mapped_column(Text, nullable=True)


class DataSourceORM(Base):
    __tablename__ = "data_sources"

    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    name_ar: Mapped[str] = mapped_column(String(200))
    name_en: Mapped[str] = mapped_column(String(200))
    category: Mapped[str] = mapped_column(String(32))
    frequency: Mapped[str] = mapped_column(String(32))
    reliability_tier: Mapped[str] = mapped_column(String(24))
    last_updated: Mapped[str] = mapped_column(String(48))
    completeness_pct: Mapped[float] = mapped_column(Float)
    epistemic_mix_json: Mapped[str] = mapped_column(Text)
    is_demo: Mapped[bool] = mapped_column(Boolean, default=True)


class DatasetVersionORM(Base):
    __tablename__ = "dataset_versions"

    vintage_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    created_at: Mapped[str] = mapped_column(String(48))
    observed_pct: Mapped[float] = mapped_column(Float)
    estimated_pct: Mapped[float] = mapped_column(Float)
    derived_pct: Mapped[float] = mapped_column(Float)
    revised_records: Mapped[int] = mapped_column(Integer)
    readiness_status: Mapped[str] = mapped_column(String(24))
    notes_ar: Mapped[str] = mapped_column(Text)
    notes_en: Mapped[str] = mapped_column(Text)


class DataQualityMetricORM(Base):
    __tablename__ = "data_quality_metrics"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    series_name_ar: Mapped[str] = mapped_column(String(200))
    series_name_en: Mapped[str] = mapped_column(String(200))
    completeness_pct: Mapped[float] = mapped_column(Float)
    staleness_hours: Mapped[int] = mapped_column(Integer)
    imputation_ratio_pct: Mapped[float] = mapped_column(Float)
    anomaly_count: Mapped[int] = mapped_column(Integer)
    readiness_gate: Mapped[str] = mapped_column(String(24))
    last_checked: Mapped[str] = mapped_column(String(48))


class ModelRegistryORM(Base):
    __tablename__ = "model_registry"

    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    version: Mapped[str] = mapped_column(String(48))
    family: Mapped[str] = mapped_column(String(48))
    status: Mapped[str] = mapped_column(String(24))  # APPROVED | CANDIDATE | EXPERIMENTAL | SUSPENDED | ARCHIVED
    aam_eligible: Mapped[bool] = mapped_column(Boolean, default=False)
    horizons_json: Mapped[str] = mapped_column(Text)
    demo_backtest_rmse: Mapped[float] = mapped_column(Float)
    demo_calibration_score: Mapped[float] = mapped_column(Float)
    approved_by: Mapped[str | None] = mapped_column(String(120), nullable=True)
    approved_at: Mapped[str | None] = mapped_column(String(48), nullable=True)
    limitations_ar: Mapped[str] = mapped_column(Text)
    limitations_en: Mapped[str] = mapped_column(Text)


class AAMWeightORM(Base):
    __tablename__ = "aam_weights"

    model_id: Mapped[str] = mapped_column(String(48), primary_key=True)
    model_name: Mapped[str] = mapped_column(String(120))
    version: Mapped[str] = mapped_column(String(48))
    weight: Mapped[float] = mapped_column(Float)
    min_bound: Mapped[float] = mapped_column(Float)
    max_bound: Mapped[float] = mapped_column(Float)
    contribution_delta_pct: Mapped[float] = mapped_column(Float)
    rationale_ar: Mapped[str] = mapped_column(Text)
    rationale_en: Mapped[str] = mapped_column(Text)


class AAMDecisionORM(Base):
    __tablename__ = "aam_decisions"

    run_id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timestamp: Mapped[str] = mapped_column(String(48))
    horizon: Mapped[str] = mapped_column(String(16))
    regime_name_ar: Mapped[str] = mapped_column(String(120))
    regime_name_en: Mapped[str] = mapped_column(String(120))
    disagreement_index: Mapped[float] = mapped_column(Float)
    disagreement_level: Mapped[str] = mapped_column(String(24))
    fallback_triggered: Mapped[bool] = mapped_column(Boolean, default=False)
    fallback_reason_ar: Mapped[str | None] = mapped_column(Text, nullable=True)
    fallback_reason_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    manifest_hash: Mapped[str] = mapped_column(String(80))


class ForecastHorizonSummaryORM(Base):
    __tablename__ = "forecast_horizon_summaries"

    horizon: Mapped[str] = mapped_column(String(16), primary_key=True)
    is_exploratory: Mapped[bool] = mapped_column(Boolean, default=False)
    demo_median_rate: Mapped[float] = mapped_column(Float)
    demo_lower_80: Mapped[float] = mapped_column(Float)
    demo_upper_80: Mapped[float] = mapped_column(Float)
    demo_lower_95: Mapped[float] = mapped_column(Float)
    demo_upper_95: Mapped[float] = mapped_column(Float)
    devaluation_risk_pct: Mapped[float] = mapped_column(Float)
    warning_status: Mapped[str] = mapped_column(String(24))
    threshold_maturity: Mapped[str] = mapped_column(String(24))


class ForecastSeriesPointORM(Base):
    __tablename__ = "forecast_series_points"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    horizon: Mapped[str] = mapped_column(String(16), index=True)
    seq_order: Mapped[int] = mapped_column(Integer)
    step_label: Mapped[str] = mapped_column(String(32))
    kind: Mapped[str] = mapped_column(String(24))
    epistemic: Mapped[str] = mapped_column(String(24))
    historical_rate: Mapped[float | None] = mapped_column(Float, nullable=True)
    demo_median: Mapped[float | None] = mapped_column(Float, nullable=True)
    demo_lower_80: Mapped[float | None] = mapped_column(Float, nullable=True)
    demo_upper_80: Mapped[float | None] = mapped_column(Float, nullable=True)
    demo_lower_95: Mapped[float | None] = mapped_column(Float, nullable=True)
    demo_upper_95: Mapped[float | None] = mapped_column(Float, nullable=True)


class RegimeTimelineORM(Base):
    __tablename__ = "regime_timeline"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    period: Mapped[str] = mapped_column(String(32), index=True)
    calm_prob: Mapped[float] = mapped_column(Float)
    pressure_prob: Mapped[float] = mapped_column(Float)
    shock_prob: Mapped[float] = mapped_column(Float)
    dominant_regime: Mapped[str] = mapped_column(String(24))
    confirmed_event_ar: Mapped[str | None] = mapped_column(Text, nullable=True)
    confirmed_event_en: Mapped[str | None] = mapped_column(Text, nullable=True)


class ExperimentRunORM(Base):
    __tablename__ = "experiment_runs"

    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    family: Mapped[str] = mapped_column(String(48))
    target_horizon: Mapped[str] = mapped_column(String(16))
    vintage_id: Mapped[str] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(24))
    demo_error_metric: Mapped[float] = mapped_column(Float)
    submitted_for_approval: Mapped[bool] = mapped_column(Boolean, default=False)
    author: Mapped[str] = mapped_column(String(120))
    created_at: Mapped[str] = mapped_column(String(48))


class ApprovalRequestORM(Base):
    __tablename__ = "approval_requests"

    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    type: Mapped[str] = mapped_column(String(48))
    title_ar: Mapped[str] = mapped_column(String(240))
    title_en: Mapped[str] = mapped_column(String(240))
    target_ref: Mapped[str] = mapped_column(String(120))
    target_entity_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    submitted_by: Mapped[str] = mapped_column(String(120))
    submitted_at: Mapped[str] = mapped_column(String(48))
    status: Mapped[str] = mapped_column(String(24))  # PENDING | APPROVED | RETURNED | REJECTED
    checklist_completed: Mapped[bool] = mapped_column(Boolean, default=False)
    summary_ar: Mapped[str] = mapped_column(Text)
    summary_en: Mapped[str] = mapped_column(Text)
    decision_rationale: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewed_by: Mapped[str | None] = mapped_column(String(120), nullable=True)
    reviewed_at: Mapped[str | None] = mapped_column(String(48), nullable=True)


class AuditEventORM(Base):
    __tablename__ = "audit_events"

    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    timestamp: Mapped[str] = mapped_column(String(48), index=True)
    actor: Mapped[str] = mapped_column(String(120))
    actor_role: Mapped[str] = mapped_column(String(24))
    action_type: Mapped[str] = mapped_column(String(64))
    target_artifact: Mapped[str] = mapped_column(String(120))
    vintage_id: Mapped[str] = mapped_column(String(64))
    manifest_hash: Mapped[str] = mapped_column(String(80), index=True)
    integrity_verified: Mapped[bool] = mapped_column(Boolean, default=True)
    payload_json: Mapped[str] = mapped_column(Text, default="{}")


class ResearchReportORM(Base):
    __tablename__ = "research_reports"

    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    title_ar: Mapped[str] = mapped_column(String(240))
    title_en: Mapped[str] = mapped_column(String(240))
    type: Mapped[str] = mapped_column(String(32))
    status: Mapped[str] = mapped_column(String(24))  # PUBLISHED | IN_REVIEW | DRAFT
    author: Mapped[str] = mapped_column(String(120))
    approved_by: Mapped[str | None] = mapped_column(String(120), nullable=True)
    published_at: Mapped[str] = mapped_column(String(48))
    vintage_id: Mapped[str] = mapped_column(String(64))
    manifest_hash: Mapped[str] = mapped_column(String(80))


class ResearchUserORM(Base):
    __tablename__ = "research_users"

    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    email: Mapped[str] = mapped_column(String(160), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(160))
    role: Mapped[str] = mapped_column(String(24))  # principal | analyst | viewer
    password_hash: Mapped[str] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[str] = mapped_column(String(48))


class EarlyWarningThresholdORM(Base):
    __tablename__ = "early_warning_thresholds"

    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    horizon: Mapped[str] = mapped_column(String(16), index=True)
    threshold_pct: Mapped[float] = mapped_column(Float)
    maturity: Mapped[str] = mapped_column(String(24))  # validated | experimental
    demo_hit_rate: Mapped[float] = mapped_column(Float)
    demo_false_alarm_rate: Mapped[float] = mapped_column(Float)
    approved_by: Mapped[str | None] = mapped_column(String(120), nullable=True)
    notes_en: Mapped[str] = mapped_column(Text)
