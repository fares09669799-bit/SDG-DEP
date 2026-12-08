from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.governance import ActorContext, RoleType, require_actor, require_roles
from app.models.entities import ApprovalRequestORM
from app.schemas.domain import ApprovalDecisionPayload, ApprovalRequestItemDTO
from app.services.approval_service import process_approval_decision

router = APIRouter(prefix="/approvals", tags=["Human Approval Center"])


def _to_approval_dto(r: ApprovalRequestORM) -> ApprovalRequestItemDTO:
    return ApprovalRequestItemDTO(
        id=r.id,
        type=r.type,  # type: ignore[arg-type]
        titleAr=r.title_ar,
        titleEn=r.title_en,
        targetRef=r.target_ref,
        submittedBy=r.submitted_by,
        submittedAt=r.submitted_at,
        status=r.status,  # type: ignore[arg-type]
        checklistCompleted=r.checklist_completed,
        summaryAr=r.summary_ar,
        summaryEn=r.summary_en,
        decisionRationale=r.decision_rationale,
        reviewedBy=r.reviewed_by,
        reviewedAt=r.reviewed_at,
    )


@router.get("", response_model=list[ApprovalRequestItemDTO])
def list_approvals(
    db: Session = Depends(get_db),
    _role: RoleType = Depends(require_roles("principal", "analyst")),
):
    rows = db.query(ApprovalRequestORM).order_by(ApprovalRequestORM.submitted_at.desc()).all()
    return [_to_approval_dto(r) for r in rows]


@router.post("/{request_id}/decide", response_model=ApprovalRequestItemDTO)
def decide_approval(
    request_id: str,
    payload: ApprovalDecisionPayload,
    db: Session = Depends(get_db),
    actor: ActorContext = Depends(require_actor("principal")),
):
    req = process_approval_decision(
        db,
        request_id=request_id,
        payload=payload,
        actor_role=actor.role,
        actor_name=actor.full_name,
        actor_email=actor.email,
    )
    return _to_approval_dto(req)
