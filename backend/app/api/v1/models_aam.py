import json

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.governance import (
    ActorContext,
    RoleType,
    get_role_context,
    require_actor,
)
from app.models.entities import AAMDecisionORM, AAMWeightORM, ModelRegistryORM, RegimeTimelineORM
from app.schemas.domain import (
    AAMDecisionRecordDTO,
    AAMRecomputePayload,
    AAMWeightEntryDTO,
    ModelRegistryEntryDTO,
    RegimeTimelinePointDTO,
)
from app.services.aam_service import recompute_governed_aam

router = APIRouter(tags=["Models & Governed AAM"])


def _to_model_dto(m: ModelRegistryORM) -> ModelRegistryEntryDTO:
    return ModelRegistryEntryDTO(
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


@router.get("/models", response_model=list[ModelRegistryEntryDTO])
def list_models(
    db: Session = Depends(get_db),
    role: RoleType = Depends(get_role_context),
):
    rows = db.query(ModelRegistryORM).all()
    if role == "viewer":
        rows = [m for m in rows if m.status == "APPROVED"]
    return [_to_model_dto(m) for m in rows]


@router.get("/aam/overview")
def get_aam_overview(
    db: Session = Depends(get_db),
    _role: RoleType = Depends(get_role_context),
):
    weights = db.query(AAMWeightORM).all()
    decisions = db.query(AAMDecisionORM).order_by(AAMDecisionORM.timestamp.desc()).all()
    approved_models = (
        db.query(ModelRegistryORM)
        .filter(ModelRegistryORM.status == "APPROVED", ModelRegistryORM.aam_eligible.is_(True))
        .all()
    )
    regime_latest = db.query(RegimeTimelineORM).order_by(RegimeTimelineORM.period.desc()).first()

    return {
        "weights": [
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
        "decisions": [
            AAMDecisionRecordDTO(
                runId=d.run_id,
                timestamp=d.timestamp,
                horizon=d.horizon,  # type: ignore[arg-type]
                regimeNameAr=d.regime_name_ar,
                regimeNameEn=d.regime_name_en,
                disagreementIndex=d.disagreement_index,
                disagreementLevel=d.disagreement_level,  # type: ignore[arg-type]
                fallbackTriggered=d.fallback_triggered,
                fallbackReasonAr=d.fallback_reason_ar,
                fallbackReasonEn=d.fallback_reason_en,
                manifestHash=d.manifest_hash,
            )
            for d in decisions
        ],
        "models": [_to_model_dto(m) for m in approved_models],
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
    }


@router.post("/aam/recompute", response_model=AAMDecisionRecordDTO)
def trigger_aam_recompute(
    payload: AAMRecomputePayload,
    db: Session = Depends(get_db),
    actor: ActorContext = Depends(require_actor("principal", "analyst")),
):
    decision = recompute_governed_aam(
        db,
        payload,
        actor_role=actor.role,
        actor_name=actor.full_name,
    )
    return AAMDecisionRecordDTO(
        runId=decision.run_id,
        timestamp=decision.timestamp,
        horizon=decision.horizon,  # type: ignore[arg-type]
        regimeNameAr=decision.regime_name_ar,
        regimeNameEn=decision.regime_name_en,
        disagreementIndex=decision.disagreement_index,
        disagreementLevel=decision.disagreement_level,  # type: ignore[arg-type]
        fallbackTriggered=decision.fallback_triggered,
        fallbackReasonAr=decision.fallback_reason_ar,
        fallbackReasonEn=decision.fallback_reason_en,
        manifestHash=decision.manifest_hash,
    )
