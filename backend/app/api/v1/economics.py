from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.governance import RoleType, get_role_context
from app.models.entities import DataSeriesPointORM
from app.services.analytics_service import SCENARIO_TEMPLATES, compute_economic_analytics

router = APIRouter(prefix="/economics", tags=["Economic Intelligence"])


@router.get("/analytics")
def get_economic_analytics(
    db: Session = Depends(get_db),
    _role: RoleType = Depends(get_role_context),
):
    series = db.query(DataSeriesPointORM).order_by(DataSeriesPointORM.date.asc()).all()
    analytics = compute_economic_analytics(series)
    return {
        **analytics,
        "scenarioTemplates": SCENARIO_TEMPLATES,
        "isDemo": True,
    }
