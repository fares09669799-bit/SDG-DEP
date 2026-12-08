from uuid import uuid4

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.governance import (
    ActorContext,
    RoleType,
    get_role_context,
    record_audit_event,
    require_actor,
    utc_now_str,
)
from app.models.entities import ApprovalRequestORM, EarlyWarningThresholdORM
from app.schemas.domain import HorizonKey

router = APIRouter(prefix="/warnings", tags=["Early Warning Thresholds"])


class ProposeThresholdPayload(BaseModel):
    horizon: HorizonKey
    thresholdPct: float = Field(..., gt=0.5, le=100.0)
    notesEn: str = Field(..., min_length=5, max_length=400)


@router.get("/thresholds")
def list_warning_thresholds(
    db: Session = Depends(get_db),
    _role: RoleType = Depends(get_role_context),
):
    rows = db.query(EarlyWarningThresholdORM).all()
    return [
        {
            "id": r.id,
            "horizon": r.horizon,
            "thresholdPct": r.threshold_pct,
            "maturity": r.maturity,
            "demoHitRate": r.demo_hit_rate,
            "demoFalseAlarmRate": r.demo_false_alarm_rate,
            "approvedBy": r.approved_by,
            "notesEn": r.notes_en,
        }
        for r in rows
    ]


@router.post("/thresholds", status_code=status.HTTP_201_CREATED)
def propose_experimental_threshold(
    payload: ProposeThresholdPayload,
    db: Session = Depends(get_db),
    actor: ActorContext = Depends(require_actor("principal", "analyst")),
):
    """
    Create an EXPERIMENTAL threshold and submit a validation request to /approvals.
    Never self-validates as scientifically approved.
    """
    thresh_id = f"EW-THRESH-{payload.horizon.upper()}-{uuid4().hex[:4].upper()}"
    thresh = EarlyWarningThresholdORM(
        id=thresh_id,
        horizon=payload.horizon,
        threshold_pct=payload.thresholdPct,
        maturity="experimental",
        demo_hit_rate=0.75,
        demo_false_alarm_rate=0.18,
        approved_by=None,
        notes_en=payload.notesEn,
    )
    db.add(thresh)

    author = actor.full_name
    apr = ApprovalRequestORM(
        id=f"APR-EW-{uuid4().hex[:5].upper()}",
        type="THRESHOLD_VALIDATION",
        title_ar=f"طلب اعتماد عتبة إنذار ({payload.horizon}: {payload.thresholdPct}%)",
        title_en=f"Early-Warning Threshold Validation ({payload.horizon}: {payload.thresholdPct}%)",
        target_ref=thresh_id,
        target_entity_id=thresh_id,
        submitted_by=author,
        submitted_at=utc_now_str(),
        status="PENDING",
        checklist_completed=True,
        summary_ar="عتبة تجريبية مقترحة للمراجعة العلمية والاعتماد.",
        summary_en=payload.notesEn,
    )
    db.add(apr)

    record_audit_event(
        db,
        actor=author,
        actor_role=actor.role,
        action_type="EXPERIMENTAL_THRESHOLD_PROPOSED",
        target_artifact=f"{thresh_id} -> {apr.id}",
        vintage_id="VINTAGE-DEMO-2026-12-08",
        payload={"horizon": payload.horizon, "threshold_pct": payload.thresholdPct},
    )
    db.commit()
    return {
        "thresholdId": thresh_id,
        "maturity": "experimental",
        "approvalRequestId": apr.id,
    }
