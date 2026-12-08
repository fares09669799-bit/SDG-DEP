from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from pydantic import BaseModel, Field

from app.core.database import get_db
from app.core.governance import (
    ActorContext,
    RoleType,
    get_role_context,
    require_actor,
    require_roles,
)
from app.models.entities import (
    AAMDecisionORM,
    AAMWeightORM,
    DataSeriesPointORM,
    ForecastHorizonSummaryORM,
    ForecastSeriesPointORM,
)
from app.schemas.domain import (
    AAMDecisionRecordDTO,
    AAMWeightEntryDTO,
    ForecastHorizonSummaryDTO,
    ForecastRunPayload,
    ForecastSeriesPointDTO,
    HorizonKey,
)
from app.services.analytics_service import (
    SCENARIO_TEMPLATES,
    compute_backtest_replay,
    run_sandbox_scenario,
)
from app.services.forecast_service import run_governed_forecast

router = APIRouter(prefix="/predictions", tags=["Predictions & Early Warning"])


class SandboxScenarioPayload(BaseModel):
    horizon: HorizonKey = "30d"
    shockPct: float = Field(default=15.0, ge=-50.0, le=100.0)
    templateId: str | None = None


@router.get("/sandbox/templates")
def list_sandbox_templates(
    _role: RoleType = Depends(get_role_context),
):
    return SCENARIO_TEMPLATES


@router.post("/sandbox")
def execute_sandbox_scenario(
    payload: SandboxScenarioPayload,
    db: Session = Depends(get_db),
    _role: RoleType = Depends(require_roles("principal", "analyst")),
):
    series = db.query(DataSeriesPointORM).order_by(DataSeriesPointORM.date.asc()).all()
    return run_sandbox_scenario(
        series,
        horizon=payload.horizon,
        shock_pct=payload.shockPct,
        template_id=payload.templateId,
    )


@router.get("/{horizon}/backtest")
def get_horizon_backtest_replay(
    horizon: HorizonKey,
    db: Session = Depends(get_db),
    _role: RoleType = Depends(get_role_context),
):
    series = db.query(DataSeriesPointORM).order_by(DataSeriesPointORM.date.asc()).all()
    return compute_backtest_replay(series, horizon)


@router.post("/run")
def execute_forecast_run(
    payload: ForecastRunPayload,
    db: Session = Depends(get_db),
    actor: ActorContext = Depends(require_actor("principal", "analyst")),
):
    return run_governed_forecast(
        db,
        horizon=payload.horizon,
        vintage_id=payload.vintageId,
        actor_role=actor.role,
        actor_name=actor.full_name,
        override_shock_pct=payload.overrideShockPct,
    )


@router.get("/{horizon}")
def get_prediction_bundle(
    horizon: HorizonKey,
    db: Session = Depends(get_db),
    _role: RoleType = Depends(get_role_context),
):
    summaries = db.query(ForecastHorizonSummaryORM).all()
    series = (
        db.query(ForecastSeriesPointORM)
        .filter(ForecastSeriesPointORM.horizon == horizon)
        .order_by(ForecastSeriesPointORM.seq_order.asc())
        .all()
    )
    if not series:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Forecast horizon '{horizon}' not found.",
        )

    weights = db.query(AAMWeightORM).all()
    latest_dec = db.query(AAMDecisionORM).order_by(AAMDecisionORM.timestamp.desc()).first()

    return {
        "summaries": [
            ForecastHorizonSummaryDTO(
                horizon=s.horizon,  # type: ignore[arg-type]
                isExploratory=s.is_exploratory,
                demoMedianRate=s.demo_median_rate,
                demoLower80=s.demo_lower_80,
                demoUpper80=s.demo_upper_80,
                demoLower95=s.demo_lower_95,
                demoUpper95=s.demo_upper_95,
                devaluationRiskPct=s.devaluation_risk_pct,
                warningStatus=s.warning_status,  # type: ignore[arg-type]
                thresholdMaturity=s.threshold_maturity,  # type: ignore[arg-type]
            )
            for s in summaries
        ],
        "series": [
            ForecastSeriesPointDTO(
                stepLabel=p.step_label,
                kind=p.kind,  # type: ignore[arg-type]
                epistemic=p.epistemic,  # type: ignore[arg-type]
                historicalRate=p.historical_rate,
                demoMedian=p.demo_median,
                demoInterval80=(
                    [p.demo_lower_80, p.demo_upper_80]
                    if p.demo_lower_80 is not None and p.demo_upper_80 is not None
                    else None
                ),
                demoInterval95=(
                    [p.demo_lower_95, p.demo_upper_95]
                    if p.demo_lower_95 is not None and p.demo_upper_95 is not None
                    else None
                ),
            )
            for p in series
        ],
        "contributions": [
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
            for w in weights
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
        "isDemo": True,
    }
