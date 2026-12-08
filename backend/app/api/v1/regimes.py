from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.entities import RegimeTimelineORM
from app.schemas.domain import RegimeTimelinePointDTO

router = APIRouter(prefix="/regimes", tags=["Regime Detection"])


@router.get("/timeline", response_model=list[RegimeTimelinePointDTO])
def get_regimes_timeline(db: Session = Depends(get_db)):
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
