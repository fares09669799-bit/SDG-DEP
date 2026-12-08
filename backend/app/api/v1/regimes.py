from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.governance import (
    ActorContext,
    RoleType,
    get_role_context,
    record_audit_event,
    require_actor,
)
from app.models.entities import DataSeriesPointORM, RegimeTimelineORM
from app.schemas.domain import RegimeTimelinePointDTO
from app.services.modeling_engine import classify_regime_state

router = APIRouter(prefix="/regimes", tags=["Regime Detection"])


@router.get("/timeline", response_model=list[RegimeTimelinePointDTO])
def get_regimes_timeline(
    db: Session = Depends(get_db),
    _role: RoleType = Depends(get_role_context),
):
    rows = db.query(RegimeTimelineORM).order_by(RegimeTimelineORM.period.asc()).all()
    return [
        RegimeTimelinePointDTO(
            period=r.period,
            calmProb=r.calm_prob,
            pressureProb=r.pressure_prob,
            shockProb=r.shock_prob,
            dominantRegime=r.dominant_regime,  # type: ignore[arg-type]
            confirmedEventAr=r.confirmed_event_ar,
            confirmedEventEn=r.confirmed_event_en,
        )
        for r in rows
    ]


@router.post("/recompute")
def recompute_current_regime(
    db: Session = Depends(get_db),
    actor: ActorContext = Depends(require_actor("principal", "analyst")),
):
    series = db.query(DataSeriesPointORM).order_by(DataSeriesPointORM.date.asc()).all()
    estimate = classify_regime_state(series)

    latest = db.query(RegimeTimelineORM).order_by(RegimeTimelineORM.period.desc()).first()
    if latest:
        latest.calm_prob = float(estimate["calmProb"])
        latest.pressure_prob = float(estimate["pressureProb"])
        latest.shock_prob = float(estimate["shockProb"])
        latest.dominant_regime = str(estimate["dominantRegime"])

    record_audit_event(
        db,
        actor=actor.full_name,
        actor_role=actor.role,
        action_type="REGIME_RECOMPUTED",
        target_artifact=f"Regime: {estimate['dominantRegime']}",
        vintage_id=series[-1].vintage_id if series else "VINTAGE-DEMO-2026-12-08",
        payload=estimate,
    )
    db.commit()
    return estimate
