import json
import os

from sqlalchemy.orm import Session

from app.core.config import is_production_like, settings
from app.core.security import hash_password
from app.models.entities import (
    AAMDecisionORM,
    AAMWeightORM,
    ApprovalRequestORM,
    AuditEventORM,
    DataQualityMetricORM,
    DataSeriesPointORM,
    DataSourceORM,
    DatasetVersionORM,
    EarlyWarningThresholdORM,
    ExperimentRunORM,
    ForecastHorizonSummaryORM,
    ForecastSeriesPointORM,
    ModelRegistryORM,
    RegimeTimelineORM,
    ResearchReportORM,
    ResearchUserORM,
)


def seed_demo_data(db: Session, *, dev_password: str | None = None) -> None:
    """
    Idempotently seed Phase 2 DEMO placeholder datasets strictly in non-production
    environments. Refuses execution in staging/production or without an explicit password.
    Never modifies or overwrites existing user accounts.
    """
    if is_production_like(settings):
        raise RuntimeError(
            f"Demo seeding is strictly forbidden when APP_ENV={settings.app_env!r}."
        )

    if db.query(ResearchUserORM).count() == 0:
        env_password = (dev_password or os.getenv("DEV_RESEARCH_PASSWORD", "")).strip()
        if not env_password:
            if settings.app_env.strip().lower() == "test":
                raise RuntimeError("Test fixture must pass an explicit dev_password.")
            raise RuntimeError(
                "DEV_RESEARCH_PASSWORD must be configured explicitly before seeding demo accounts."
            )
        db.add_all(
            [
                ResearchUserORM(
                    id="USR-PRINCIPAL",
                    email="principal@sdg-dep.local",
                    full_name="Principal Researcher",
                    role="principal",
                    password_hash=hash_password(env_password),
                    is_active=True,
                    created_at="2026-12-08 00:00:00 UTC",
                ),
                ResearchUserORM(
                    id="USR-ANALYST",
                    email="analyst@sdg-dep.local",
                    full_name="Research Analyst",
                    role="analyst",
                    password_hash=hash_password(env_password),
                    is_active=True,
                    created_at="2026-12-08 00:00:00 UTC",
                ),
                ResearchUserORM(
                    id="USR-VIEWER",
                    email="viewer@sdg-dep.local",
                    full_name="Institutional Viewer",
                    role="viewer",
                    password_hash=hash_password(env_password),
                    is_active=True,
                    created_at="2026-12-08 00:00:00 UTC",
                ),
            ]
        )
        db.commit()

    if db.query(EarlyWarningThresholdORM).count() == 0:
        db.add_all(
            [
                EarlyWarningThresholdORM(
                    id="EW-THRESH-7D-v1",
                    horizon="7d",
                    threshold_pct=3.0,
                    maturity="validated",
                    demo_hit_rate=0.84,
                    demo_false_alarm_rate=0.09,
                    approved_by="Principal Researcher",
                    notes_en="Short-term momentum shock threshold (DEMO validated).",
                ),
                EarlyWarningThresholdORM(
                    id="EW-THRESH-30D-v1",
                    horizon="30d",
                    threshold_pct=7.5,
                    maturity="validated",
                    demo_hit_rate=0.81,
                    demo_false_alarm_rate=0.12,
                    approved_by="Principal Researcher",
                    notes_en="Monthly liquidity & parallel spread threshold (DEMO validated).",
                ),
                EarlyWarningThresholdORM(
                    id="EW-THRESH-90D-v2",
                    horizon="90d",
                    threshold_pct=15.0,
                    maturity="experimental",
                    demo_hit_rate=0.76,
                    demo_false_alarm_rate=0.19,
                    approved_by=None,
                    notes_en="Experimental 90d threshold awaiting shock-regime validation.",
                ),
                EarlyWarningThresholdORM(
                    id="EW-THRESH-6M-EXP",
                    horizon="6-12m",
                    threshold_pct=25.0,
                    maturity="experimental",
                    demo_hit_rate=0.69,
                    demo_false_alarm_rate=0.24,
                    approved_by=None,
                    notes_en="Exploratory structural threshold — research only.",
                ),
            ]
        )
        db.commit()

    if db.query(DatasetVersionORM).count() > 0:
        return

    db.add_all(
        [
            DataSeriesPointORM(
                date="2026-07",
                official_rate=100.0,
                parallel_rate=118.5,
                spread_pct=18.5,
                epistemic="observed",
                vintage_id="VINTAGE-DEMO-2026-12-08",
            ),
            DataSeriesPointORM(
                date="2026-08",
                official_rate=102.0,
                parallel_rate=124.0,
                spread_pct=21.6,
                epistemic="revised",
                vintage_id="VINTAGE-DEMO-2026-12-08",
                event_note="DEMO Event A: Liquidity adjustment note",
            ),
            DataSeriesPointORM(
                date="2026-09",
                official_rate=104.5,
                parallel_rate=131.2,
                spread_pct=25.6,
                epistemic="observed",
                vintage_id="VINTAGE-DEMO-2026-12-08",
            ),
            DataSeriesPointORM(
                date="2026-10",
                official_rate=106.0,
                parallel_rate=136.8,
                spread_pct=29.1,
                epistemic="estimated",
                vintage_id="VINTAGE-DEMO-2026-12-08",
            ),
            DataSeriesPointORM(
                date="2026-11",
                official_rate=108.0,
                parallel_rate=141.0,
                spread_pct=30.6,
                epistemic="derived",
                vintage_id="VINTAGE-DEMO-2026-12-08",
                event_note="DEMO Event B: Trade corridor friction",
            ),
            DataSeriesPointORM(
                date="2026-12",
                official_rate=109.5,
                parallel_rate=144.2,
                spread_pct=31.7,
                epistemic="observed",
                vintage_id="VINTAGE-DEMO-2026-12-08",
            ),
        ]
    )

    db.add_all(
        [
            DataSourceORM(
                id="SRC-DEMO-01",
                name_ar="نشرة الصرف المرجعية (مصدر رسمي تجريبي)",
                name_en="Official Reference Bulletin (DEMO Source)",
                category="official",
                frequency="daily",
                reliability_tier="tier-1",
                last_updated="2026-12-08 08:00 UTC",
                completeness_pct=98.4,
                epistemic_mix_json=json.dumps(["observed", "revised"]),
                is_demo=True,
            ),
            DataSourceORM(
                id="SRC-DEMO-02",
                name_ar="رصد السوق الموازي المجمّع (مصدر تجريبي)",
                name_en="Parallel Market Composite Feed (DEMO Source)",
                category="parallel",
                frequency="daily",
                reliability_tier="tier-2",
                last_updated="2026-12-08 07:30 UTC",
                completeness_pct=86.2,
                epistemic_mix_json=json.dumps(["observed", "estimated"]),
                is_demo=True,
            ),
            DataSourceORM(
                id="SRC-DEMO-03",
                name_ar="مؤشرات الضغط النقدي الكلي (مشتق تجريبي)",
                name_en="Macro Monetary Pressure Index (DEMO Derived)",
                category="macro",
                frequency="monthly",
                reliability_tier="tier-1",
                last_updated="2026-12-01 00:00 UTC",
                completeness_pct=91.0,
                epistemic_mix_json=json.dumps(["derived", "revised"]),
                is_demo=True,
            ),
            DataSourceORM(
                id="SRC-DEMO-04",
                name_ar="سجل الأحداث الهيكلية المؤكدة (DEMO)",
                name_en="Confirmed Structural Events Registry (DEMO)",
                category="events",
                frequency="event-driven",
                reliability_tier="tier-1",
                last_updated="2026-12-05 14:20 UTC",
                completeness_pct=100.0,
                epistemic_mix_json=json.dumps(["observed"]),
                is_demo=True,
            ),
        ]
    )

    db.add_all(
        [
            DatasetVersionORM(
                vintage_id="VINTAGE-DEMO-2026-12-08",
                created_at="2026-12-08 08:15 UTC",
                observed_pct=68.5,
                estimated_pct=14.2,
                derived_pct=12.3,
                revised_records=4,
                readiness_status="pass",
                notes_ar="إصدار عرض تجريبي محدث مع مراجعة 4 نقاط تاريخية",
                notes_en="DEMO snapshot with 4 revised historical observations",
            ),
            DatasetVersionORM(
                vintage_id="VINTAGE-DEMO-2026-12-01",
                created_at="2026-12-01 08:10 UTC",
                observed_pct=65.0,
                estimated_pct=17.5,
                derived_pct=12.5,
                revised_records=2,
                readiness_status="warning",
                notes_ar="إصدار عرض سابق — تأخر مؤقت في الرصد الموازي التجريبي",
                notes_en="Prior DEMO snapshot — temporary lag in parallel proxy feed",
            ),
        ]
    )

    db.add_all(
        [
            DataQualityMetricORM(
                id="DQ-01",
                series_name_ar="سلسلة السعر الرسمي (DEMO)",
                series_name_en="Official Exchange Rate Series (DEMO)",
                completeness_pct=98.4,
                staleness_hours=4,
                imputation_ratio_pct=1.6,
                anomaly_count=0,
                readiness_gate="pass",
                last_checked="2026-12-08 08:15 UTC",
            ),
            DataQualityMetricORM(
                id="DQ-02",
                series_name_ar="سلسلة السوق الموازي (DEMO)",
                series_name_en="Parallel Market Series (DEMO)",
                completeness_pct=86.2,
                staleness_hours=14,
                imputation_ratio_pct=13.8,
                anomaly_count=2,
                readiness_gate="warning",
                last_checked="2026-12-08 08:15 UTC",
            ),
            DataQualityMetricORM(
                id="DQ-03",
                series_name_ar="مؤشر فجوة السيولة المشتق (DEMO)",
                series_name_en="Derived Liquidity Spread Index (DEMO)",
                completeness_pct=91.0,
                staleness_hours=24,
                imputation_ratio_pct=9.0,
                anomaly_count=1,
                readiness_gate="pass",
                last_checked="2026-12-08 08:15 UTC",
            ),
            DataQualityMetricORM(
                id="DQ-04",
                series_name_ar="سلسلة الاحتياطي الأجنبي الوسيطة (DEMO)",
                series_name_en="Foreign Reserve Proxy Series (DEMO)",
                completeness_pct=64.0,
                staleness_hours=96,
                imputation_ratio_pct=36.0,
                anomaly_count=4,
                readiness_gate="blocked",
                last_checked="2026-12-08 08:15 UTC",
            ),
        ]
    )

    db.add_all(
        [
            ModelRegistryORM(
                id="MDL-ECM-01",
                name="VECM-Macro-Baseline (DEMO)",
                version="v2.4.0-approved",
                family="Econometric",
                status="APPROVED",
                aam_eligible=True,
                horizons_json=json.dumps(["30d", "90d", "6-12m"]),
                demo_backtest_rmse=2.14,
                demo_calibration_score=0.91,
                approved_by="Principal Researcher",
                approved_at="2026-11-18",
                limitations_ar="يفترض استقرار معاملات التكامل المشترك على المدى المتوسط (DEMO).",
                limitations_en="Assumes medium-term cointegration stability (DEMO).",
            ),
            ModelRegistryORM(
                id="MDL-HYB-02",
                name="Regime-TFT-Hybrid (DEMO)",
                version="v1.8.2-approved",
                family="Deep Hybrid",
                status="APPROVED",
                aam_eligible=True,
                horizons_json=json.dumps(["7d", "30d", "90d"]),
                demo_backtest_rmse=1.78,
                demo_calibration_score=0.93,
                approved_by="Principal Researcher",
                approved_at="2026-11-29",
                limitations_ar="حساس لارتفاع نسبة البيانات المقدّرة في السوق الموازي (DEMO).",
                limitations_en="Sensitive to high imputation ratios in parallel market feeds (DEMO).",
            ),
            ModelRegistryORM(
                id="MDL-ML-03",
                name="Quantile-GBM-Spread (DEMO)",
                version="v3.1.0-approved",
                family="Machine Learning",
                status="APPROVED",
                aam_eligible=True,
                horizons_json=json.dumps(["7d", "30d"]),
                demo_backtest_rmse=1.92,
                demo_calibration_score=0.89,
                approved_by="Principal Researcher",
                approved_at="2026-11-10",
                limitations_ar="مخصص للآفاق القصيرة فقط ولا يستنتج فوق 30 يوماً (DEMO).",
                limitations_en="Scoped to short horizons only; not calibrated beyond 30d (DEMO).",
            ),
            ModelRegistryORM(
                id="MDL-EXP-04",
                name="Neural-State-Space-Cand (DEMO)",
                version="v0.9.4-candidate",
                family="Deep Hybrid",
                status="EXPERIMENTAL",
                aam_eligible=False,
                horizons_json=json.dumps(["7d", "30d", "90d"]),
                demo_backtest_rmse=1.69,
                demo_calibration_score=0.84,
                limitations_ar="نموذج تجريبي غير معتمد — محظور دخوله في AAM حتى اجتياز بوابة الاعتماد.",
                limitations_en="Experimental model — excluded from AAM until Principal Researcher approval.",
            ),
        ]
    )

    db.add_all(
        [
            AAMWeightORM(
                model_id="MDL-HYB-02",
                model_name="Regime-TFT-Hybrid (DEMO)",
                version="v1.8.2-approved",
                weight=0.48,
                min_bound=0.2,
                max_bound=0.6,
                contribution_delta_pct=1.8,
                rationale_ar="تفوق في استقرار النظام الانتقالي الحالي ضمن سقف الوزن 60% (DEMO).",
                rationale_en="Stronger fit in current elevated-pressure regime within 60% cap (DEMO).",
            ),
            AAMWeightORM(
                model_id="MDL-ECM-01",
                model_name="VECM-Macro-Baseline (DEMO)",
                version="v2.4.0-approved",
                weight=0.32,
                min_bound=0.15,
                max_bound=0.5,
                contribution_delta_pct=0.9,
                rationale_ar="يوفر مرساة توازن هيكلية تقلل التذبذب في الأفق المتوسط (DEMO).",
                rationale_en="Provides structural equilibrium anchor reducing medium-horizon variance (DEMO).",
            ),
            AAMWeightORM(
                model_id="MDL-ML-03",
                model_name="Quantile-GBM-Spread (DEMO)",
                version="v3.1.0-approved",
                weight=0.2,
                min_bound=0.1,
                max_bound=0.4,
                contribution_delta_pct=1.2,
                rationale_ar="يرصد زخم الفجوة قصير الأمد ضمن حدود الأمان الدنيا (DEMO).",
                rationale_en="Captures short-term parallel spread momentum within safe weight floor (DEMO).",
            ),
        ]
    )

    db.add_all(
        [
            AAMDecisionORM(
                run_id="AAM-RUN-DEMO-104",
                timestamp="2026-12-08 08:20 UTC",
                horizon="30d",
                regime_name_ar="ضغط سيولة مرتفع (DEMO)",
                regime_name_en="Elevated Liquidity Pressure (DEMO)",
                disagreement_index=0.18,
                disagreement_level="low",
                fallback_triggered=False,
                manifest_hash="sha256:9f84c2...demo01",
            ),
            AAMDecisionORM(
                run_id="AAM-RUN-DEMO-103",
                timestamp="2026-12-06 08:20 UTC",
                horizon="90d",
                regime_name_ar="ضغط سيولة مرتفع (DEMO)",
                regime_name_en="Elevated Liquidity Pressure (DEMO)",
                disagreement_index=0.41,
                disagreement_level="moderate",
                fallback_triggered=False,
                manifest_hash="sha256:4a71e9...demo02",
            ),
            AAMDecisionORM(
                run_id="AAM-RUN-DEMO-099",
                timestamp="2026-11-28 08:20 UTC",
                horizon="6-12m",
                regime_name_ar="نظام تحوّل هيكلي (DEMO)",
                regime_name_en="Structural Transition Regime (DEMO)",
                disagreement_index=0.72,
                disagreement_level="high",
                fallback_triggered=True,
                fallback_reason_ar="تجاوز تشتت النماذج الحد الموثق؛ تفعيل المرساة الهيكلية الآمنة (DEMO).",
                fallback_reason_en="Inter-model dispersion exceeded policy threshold; safe structural fallback activated (DEMO).",
                manifest_hash="sha256:2c10b7...demo03",
            ),
        ]
    )

    db.add_all(
        [
            ForecastHorizonSummaryORM(
                horizon="7d",
                is_exploratory=False,
                demo_median_rate=145.6,
                demo_lower_80=143.9,
                demo_upper_80=147.8,
                demo_lower_95=142.5,
                demo_upper_95=149.2,
                devaluation_risk_pct=18.0,
                warning_status="normal",
                threshold_maturity="validated",
            ),
            ForecastHorizonSummaryORM(
                horizon="30d",
                is_exploratory=False,
                demo_median_rate=149.4,
                demo_lower_80=145.2,
                demo_upper_80=154.6,
                demo_lower_95=143.0,
                demo_upper_95=158.1,
                devaluation_risk_pct=39.5,
                warning_status="elevated",
                threshold_maturity="validated",
            ),
            ForecastHorizonSummaryORM(
                horizon="90d",
                is_exploratory=False,
                demo_median_rate=156.8,
                demo_lower_80=148.5,
                demo_upper_80=166.9,
                demo_lower_95=144.2,
                demo_upper_95=173.4,
                devaluation_risk_pct=54.0,
                warning_status="severe",
                threshold_maturity="experimental",
            ),
            ForecastHorizonSummaryORM(
                horizon="6-12m",
                is_exploratory=True,
                demo_median_rate=171.0,
                demo_lower_80=152.0,
                demo_upper_80=194.5,
                demo_lower_95=143.0,
                demo_upper_95=209.0,
                devaluation_risk_pct=61.0,
                warning_status="elevated",
                threshold_maturity="experimental",
            ),
        ]
    )

    forecast_paths = {
        "7d": [
            ("T-3", "historical", "observed", 142.8, None, None, None, None, None),
            ("T-2", "historical", "observed", 143.5, None, None, None, None, None),
            ("T-1", "historical", "estimated", 143.9, None, None, None, None, None),
            ("T0", "historical", "observed", 144.2, None, None, None, None, None),
            ("+2d", "forecast", "derived", None, 144.7, 143.8, 145.7, 143.1, 146.4),
            ("+4d", "forecast", "derived", None, 145.1, 143.9, 146.6, 142.8, 147.8),
            ("+7d", "forecast", "derived", None, 145.6, 143.9, 147.8, 142.5, 149.2),
        ],
        "30d": [
            ("T-2m", "historical", "observed", 136.8, None, None, None, None, None),
            ("T-1m", "historical", "revised", 141.0, None, None, None, None, None),
            ("T0", "historical", "observed", 144.2, None, None, None, None, None),
            ("+10d", "forecast", "derived", None, 146.1, 144.4, 148.9, 143.2, 150.8),
            ("+20d", "forecast", "derived", None, 147.8, 144.9, 151.9, 143.1, 154.7),
            ("+30d", "forecast", "derived", None, 149.4, 145.2, 154.6, 143.0, 158.1),
        ],
        "90d": [
            ("T-3m", "historical", "observed", 131.2, None, None, None, None, None),
            ("T-2m", "historical", "estimated", 136.8, None, None, None, None, None),
            ("T-1m", "historical", "revised", 141.0, None, None, None, None, None),
            ("T0", "historical", "observed", 144.2, None, None, None, None, None),
            ("+30d", "forecast", "derived", None, 149.4, 145.2, 154.6, 143.0, 158.1),
            ("+60d", "forecast", "derived", None, 153.1, 147.0, 160.8, 143.8, 166.0),
            ("+90d", "forecast", "derived", None, 156.8, 148.5, 166.9, 144.2, 173.4),
        ],
        "6-12m": [
            ("T-6m", "historical", "observed", 118.5, None, None, None, None, None),
            ("T-3m", "historical", "observed", 131.2, None, None, None, None, None),
            ("T0", "historical", "observed", 144.2, None, None, None, None, None),
            ("+3m", "forecast", "derived", None, 156.8, 148.5, 166.9, 144.2, 173.4),
            ("+6m (Exp)", "forecast", "derived", None, 164.2, 150.4, 181.2, 143.5, 192.8),
            ("+12m (Exp)", "forecast", "derived", None, 171.0, 152.0, 194.5, 143.0, 209.0),
        ],
    }

    for horizon_key, rows in forecast_paths.items():
        for idx, row in enumerate(rows):
            db.add(
                ForecastSeriesPointORM(
                    horizon=horizon_key,
                    seq_order=idx,
                    step_label=row[0],
                    kind=row[1],
                    epistemic=row[2],
                    historical_rate=row[3],
                    demo_median=row[4],
                    demo_lower_80=row[5],
                    demo_upper_80=row[6],
                    demo_lower_95=row[7],
                    demo_upper_95=row[8],
                )
            )

    db.add_all(
        [
            RegimeTimelineORM(
                period="2026-07",
                calm_prob=0.68,
                pressure_prob=0.26,
                shock_prob=0.06,
                dominant_regime="calm",
            ),
            RegimeTimelineORM(
                period="2026-08",
                calm_prob=0.42,
                pressure_prob=0.47,
                shock_prob=0.11,
                dominant_regime="pressure",
                confirmed_event_ar="حدث مؤكد (DEMO): تعديل سياسات السيولة",
                confirmed_event_en="Confirmed Event (DEMO): Liquidity Policy Adjustment",
            ),
            RegimeTimelineORM(
                period="2026-09",
                calm_prob=0.25,
                pressure_prob=0.59,
                shock_prob=0.16,
                dominant_regime="pressure",
            ),
            RegimeTimelineORM(
                period="2026-10",
                calm_prob=0.18,
                pressure_prob=0.57,
                shock_prob=0.25,
                dominant_regime="pressure",
            ),
            RegimeTimelineORM(
                period="2026-11",
                calm_prob=0.11,
                pressure_prob=0.54,
                shock_prob=0.35,
                dominant_regime="pressure",
                confirmed_event_ar="حدث مؤكد (DEMO): اضطراب إمدادات تجارية",
                confirmed_event_en="Confirmed Event (DEMO): Trade Corridor Disruption",
            ),
            RegimeTimelineORM(
                period="2026-12",
                calm_prob=0.12,
                pressure_prob=0.61,
                shock_prob=0.27,
                dominant_regime="pressure",
            ),
        ]
    )

    db.add_all(
        [
            ExperimentRunORM(
                id="EXP-DEMO-401",
                name="Neural-State-Space-Cand-Fold5",
                family="Deep Hybrid",
                target_horizon="30d",
                vintage_id="VINTAGE-DEMO-2026-12-08",
                status="COMPLETED",
                demo_error_metric=1.69,
                submitted_for_approval=True,
                author="Research Analyst",
                created_at="2026-12-07 15:40 UTC",
            ),
            ExperimentRunORM(
                id="EXP-DEMO-402",
                name="Bayesian-VAR-Spread-Ablation",
                family="Econometric",
                target_horizon="90d",
                vintage_id="VINTAGE-DEMO-2026-12-08",
                status="RUNNING",
                demo_error_metric=2.08,
                submitted_for_approval=False,
                author="Research Analyst",
                created_at="2026-12-08 09:05 UTC",
            ),
            ExperimentRunORM(
                id="EXP-DEMO-398",
                name="LSTM-Unbounded-Test",
                family="Deep Hybrid",
                target_horizon="7d",
                vintage_id="VINTAGE-DEMO-2026-12-01",
                status="FAILED",
                demo_error_metric=4.52,
                submitted_for_approval=False,
                author="Research Analyst",
                created_at="2026-12-02 11:12 UTC",
            ),
        ]
    )

    db.add_all(
        [
            ApprovalRequestORM(
                id="APR-DEMO-21",
                type="MODEL_PROMOTION",
                title_ar="طلب ترقية النموذج Neural-State-Space-Cand (DEMO)",
                title_en="Model Promotion Request: Neural-State-Space-Cand (DEMO)",
                target_ref="MDL-EXP-04 / v0.9.4-candidate",
                target_entity_id="MDL-EXP-04",
                submitted_by="Research Analyst",
                submitted_at="2026-12-07 16:10 UTC",
                status="PENDING",
                checklist_completed=True,
                summary_ar="تحسن في خطأ المعايرة بأفق 30 يوماً، مع حساسية باقية تجاه فجوات الرصد الموازي.",
                summary_en="Improved 30d calibration error; remaining sensitivity to parallel feed gaps.",
            ),
            ApprovalRequestORM(
                id="APR-DEMO-20",
                type="THRESHOLD_VALIDATION",
                title_ar="طلب اعتماد عتبة الإنذار المبكر لأفق 90 يوماً (DEMO)",
                title_en="Early-Warning Threshold Validation Request — 90d (DEMO)",
                target_ref="EW-THRESH-90D-v2",
                target_entity_id=None,
                submitted_by="Research Analyst",
                submitted_at="2026-12-04 12:30 UTC",
                status="PENDING",
                checklist_completed=False,
                summary_ar="ينتظر استكمال اختبار الاستقرار عبر نظام الصدمة الحادة قبل الاعتماد.",
                summary_en="Awaiting shock-regime stability check before Principal Researcher sign-off.",
            ),
            ApprovalRequestORM(
                id="APR-DEMO-18",
                type="AAM_POLICY",
                title_ar="تحديث سقف وزن Regime-TFT-Hybrid إلى 60% (DEMO)",
                title_en="Update Regime-TFT-Hybrid Weight Cap to 60% (DEMO)",
                target_ref="AAM-POL-v1.4",
                target_entity_id=None,
                submitted_by="Research Analyst",
                submitted_at="2026-11-29 10:00 UTC",
                status="APPROVED",
                checklist_completed=True,
                summary_ar="تمت الموافقة من الباحث الرئيسي وتوثيق القرار في سجل التدقيق.",
                summary_en="Approved by Principal Researcher and logged to immutable audit trail.",
                reviewed_by="Principal Researcher",
                reviewed_at="2026-11-29 10:15 UTC",
            ),
        ]
    )

    db.add_all(
        [
            AuditEventORM(
                id="AUD-DEMO-9012",
                timestamp="2026-12-08 08:20:14 UTC",
                actor="Governed AAM Engine",
                actor_role="analyst",
                action_type="AAM_INFERENCE_RUN",
                target_artifact="AAM-RUN-DEMO-104 (30d)",
                vintage_id="VINTAGE-DEMO-2026-12-08",
                manifest_hash="sha256:9f84c2...demo01",
                integrity_verified=True,
                payload_json=json.dumps({"horizon": "30d", "disagreement": 0.18}),
            ),
            AuditEventORM(
                id="AUD-DEMO-9011",
                timestamp="2026-12-08 08:15:02 UTC",
                actor="Data Quality Pipeline",
                actor_role="analyst",
                action_type="VINTAGE_SNAPSHOT_SEALED",
                target_artifact="VINTAGE-DEMO-2026-12-08",
                vintage_id="VINTAGE-DEMO-2026-12-08",
                manifest_hash="sha256:7d31a0...vntg08",
                integrity_verified=True,
                payload_json=json.dumps({"revised_records": 4}),
            ),
            AuditEventORM(
                id="AUD-DEMO-9008",
                timestamp="2026-11-29 10:15:40 UTC",
                actor="Principal Researcher",
                actor_role="principal",
                action_type="MODEL_APPROVED_FOR_AAM",
                target_artifact="MDL-HYB-02 v1.8.2-approved",
                vintage_id="VINTAGE-DEMO-2026-11-29",
                manifest_hash="sha256:3b90f4...aprv18",
                integrity_verified=True,
                payload_json=json.dumps({"approval_id": "APR-DEMO-18"}),
            ),
            AuditEventORM(
                id="AUD-DEMO-9004",
                timestamp="2026-11-28 08:20:09 UTC",
                actor="Governed AAM Engine",
                actor_role="analyst",
                action_type="AAM_FALLBACK_TRIGGERED",
                target_artifact="AAM-RUN-DEMO-099 (6-12m)",
                vintage_id="VINTAGE-DEMO-2026-11-28",
                manifest_hash="sha256:2c10b7...demo03",
                integrity_verified=True,
                payload_json=json.dumps({"disagreement": 0.72}),
            ),
        ]
    )

    db.add_all(
        [
            ResearchReportORM(
                id="RPT-DEMO-2026-12",
                title_ar="المذكرة البحثية الشهرية للضغوط النقدية — ديسمبر 2026 (DEMO)",
                title_en="Monthly Monetary Pressure Research Brief — Dec 2026 (DEMO)",
                type="periodic",
                status="PUBLISHED",
                author="Research Analyst",
                approved_by="Principal Researcher",
                published_at="2026-12-05",
                vintage_id="VINTAGE-DEMO-2026-12-01",
                manifest_hash="sha256:88ac12...rpt12",
            ),
            ResearchReportORM(
                id="RPT-DEMO-EW-09",
                title_ar="تقييم إشارات الإنذار المبكر وتعارض النماذج (مسودة DEMO)",
                title_en="Early-Warning Signals & Model Disagreement Assessment (DEMO Draft)",
                type="early_warning",
                status="IN_REVIEW",
                author="Research Analyst",
                approved_by=None,
                published_at="2026-12-08",
                vintage_id="VINTAGE-DEMO-2026-12-08",
                manifest_hash="sha256:55be91...rpt09",
            ),
        ]
    )

    db.commit()


if __name__ == "__main__":
    from app.core.database import Base, SessionLocal, engine

    if is_production_like(settings):
        raise SystemExit(f"Refusing demo seed CLI in APP_ENV={settings.app_env!r}.")
    if settings.auto_create_tables:
        Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    try:
        seed_demo_data(session)
        print("Demo seed completed successfully.")
    finally:
        session.close()
