import json

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.governance import get_role_context
from app.models.entities import (
    AAMDecisionORM,
    AAMWeightORM,
    AuditEventORM,
    DataSeriesPointORM,
    ForecastHorizonSummaryORM,
    ModelRegistryORM,
    RegimeTimelineORM,
)
from app.schemas.domain import (
    AAMDecisionRecordDTO,
    AAMWeightEntryDTO,
    ActivityLogItemDTO,
    DataSeriesPointDTO,
    ForecastHorizonSummaryDTO,
    ModelRegistryEntryDTO,
    RegimeTimelinePointDTO,
)

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/overview")
def get_dashboard_overview(
    db: Session = Depends(get_db),
    role: str = Depends(get_role_context),
):
    series_rows = db.query(DataSeriesPointORM).order_by(DataSeriesPointORM.date.asc()).all()
    horizon_rows = db.query(ForecastHorizonSummaryORM).all()
    weight_rows = db.query(AAMWeightORM).all()
    latest_dec = db.query(AAMDecisionORM).order_by(AAMDecisionORM.timestamp.desc()).first()
    model_rows = db.query(ModelRegistryORM).all()
    if role == "viewer":
        model_rows = [m for m in model_rows if m.status == "APPROVED"]
    regime_latest = db.query(RegimeTimelineORM).order_by(RegimeTimelineORM.period.desc()).first()
    activities: list[ActivityLogItemDTO] = []
    if role != "viewer":
        audit_rows = db.query(AuditEventORM).order_by(AuditEventORM.timestamp.desc()).limit(5).all()
        activities = [
            ActivityLogItemDTO(
                id=ev.id,
                timestamp=ev.timestamp,
                actor=ev.actor,
                messageAr=f"{ev.action_type}: {ev.target_artifact}",
                messageEn=f"{ev.action_type}: {ev.target_artifact}",
                route="/audit",
            )
            for ev in audit_rows
        ]

    return {
        "series": [
            DataSeriesPointDTO(
                date=r.date,
                officialRate=r.official_rate,
                parallelRate=r.parallel_rate,
                spreadPct=r.spread_pct,
                epistemic=r.epistemic,  # type: ignore[arg-type]
                vintageId=r.vintage_id,
                eventNote=r.event_note,
            )
            for r in series_rows
        ],
        "horizons": [
            ForecastHorizonSummaryDTO(
                horizon=h.horizon,  # type: ignore[arg-type]
                isExploratory=h.is_exploratory,
                demoMedianRate=h.demo_median_rate,
                demoLower80=h.demo_lower_80,
                demoUpper80=h.demo_upper_80,
                demoLower95=h.demo_lower_95,
                demoUpper95=h.demo_upper_95,
                devaluationRiskPct=h.devaluation_risk_pct,
                warningStatus=h.warning_status,  # type: ignore[arg-type]
                thresholdMaturity=h.threshold_maturity,  # type: ignore[arg-type]
            )
            for h in horizon_rows
        ],
        "aamWeights": [
            AAMWeightEntryDTO(
                modelId=w.model_id,
                modelName=w.model_name,
                version=w.version,
                weight=w.weight,
                minBound=w.min_bound,
                maxBound=w.max_bound,
                contributionDeltaPct=w.contribution_delta_pct,
                rationaleAr=w.rationale_ar,
                rationaleEn=w.rationale_en,
            )
            for w in weight_rows
        ],
        "latestDecision": (
            AAMDecisionRecordDTO(
                runId=latest_dec.run_id,
                timestamp=latest_dec.timestamp,
                horizon=latest_dec.horizon,  # type: ignore[arg-type]
                regimeNameAr=latest_dec.regime_name_ar,
                regimeNameEn=latest_dec.regime_name_en,
                disagreementIndex=latest_dec.disagreement_index,
                disagreementLevel=latest_dec.disagreement_level,  # type: ignore[arg-type]
                fallbackTriggered=latest_dec.fallback_triggered,
                fallbackReasonAr=latest_dec.fallback_reason_ar,
                fallbackReasonEn=latest_dec.fallback_reason_en,
                manifestHash=latest_dec.manifest_hash,
            )
            if latest_dec
            else None
        ),
        "models": [
            ModelRegistryEntryDTO(
                id=m.id,
                name=m.name,
                version=m.version,
                family=m.family,  # type: ignore[arg-type]
                status=m.status,  # type: ignore[arg-type]
                aamEligible=m.aam_eligible,
                horizons=json.loads(m.horizons_json),
                demoBacktestRmse=m.demo_backtest_rmse,
                demoCalibrationScore=m.demo_calibration_score,
                approvedBy=m.approved_by,
                approvedAt=m.approved_at,
                limitationsAr=m.limitations_ar,
                limitationsEn=m.limitations_en,
            )
            for m in model_rows
        ],
        "activities": activities,
        "regimeLatest": (
            RegimeTimelinePointDTO(
                period=regime_latest.period,
                calmProb=regime_latest.calm_prob,
                pressureProb=regime_latest.pressure_prob,
                shockProb=regime_latest.shock_prob,
                dominantRegime=regime_latest.dominant_regime,  # type: ignore[arg-type]
                confirmedEventAr=regime_latest.confirmed_event_ar,
                confirmedEventEn=regime_latest.confirmed_event_en,
            )
            if regime_latest
            else None
        ),
        "isDemo": True,
    }
