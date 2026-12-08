from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.governance import RoleType, record_audit_event, utc_now_str
from app.models.entities import (
    ApprovalRequestORM,
    EarlyWarningThresholdORM,
    ModelRegistryORM,
    ResearchReportORM,
)
from app.schemas.domain import ApprovalDecisionPayload


def process_approval_decision(
    db: Session,
    *,
    request_id: str,
    payload: ApprovalDecisionPayload,
    actor_role: RoleType,
    actor_name: str = "Dev Context (Principal)",
    actor_email: str | None = None,
) -> ApprovalRequestORM:
    """
    Human Governance Gate:
    - Enforces Principal Researcher exclusivity (never automated or self-approved).
    - Requires mandatory checklist completion before granting APPROVED status.
    - Propagates status transitions to Model Registry / Research Reports and writes an Audit record.
    """
    if actor_role != "principal":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the Principal Researcher may approve, return, or reject governance requests.",
        )

    req = db.query(ApprovalRequestORM).filter(ApprovalRequestORM.id == request_id).first()
    if req is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Approval request not found.")

    if req.status != "PENDING":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Request '{request_id}' is already finalized with status '{req.status}'.",
        )

    if payload.decision == "APPROVED" and not req.checklist_completed:
        raise HTTPException(
            status_code=422,
            detail="Cannot approve request while mandatory governance checklist is incomplete.",
        )

    reviewer_label = actor_name.strip() or actor_email or "Principal"
    now_str = utc_now_str()
    req.status = payload.decision
    req.decision_rationale = payload.rationale
    req.reviewed_by = reviewer_label
    req.reviewed_at = now_str

    action_type = f"APPROVAL_{payload.decision}"
    if payload.decision == "APPROVED" and req.type == "MODEL_PROMOTION" and req.target_entity_id:
        model = db.query(ModelRegistryORM).filter(ModelRegistryORM.id == req.target_entity_id).first()
        if model:
            model.status = "APPROVED"
            model.aam_eligible = True
            model.approved_by = reviewer_label
            model.approved_at = now_str[:10]
            action_type = "MODEL_APPROVED_FOR_AAM"
    elif payload.decision == "APPROVED" and req.type == "REPORT_PUBLICATION" and req.target_entity_id:
        report = db.query(ResearchReportORM).filter(ResearchReportORM.id == req.target_entity_id).first()
        if report:
            report.status = "PUBLISHED"
            report.approved_by = reviewer_label
            action_type = "REPORT_PUBLISHED"
    elif payload.decision == "APPROVED" and req.type == "THRESHOLD_VALIDATION" and req.target_entity_id:
        thresh = (
            db.query(EarlyWarningThresholdORM)
            .filter(EarlyWarningThresholdORM.id == req.target_entity_id)
            .first()
        )
        if thresh:
            thresh.maturity = "validated"
            thresh.approved_by = reviewer_label
            action_type = "WARNING_THRESHOLD_VALIDATED"

    record_audit_event(
        db,
        actor=reviewer_label,
        actor_role="principal",
        action_type=action_type,
        target_artifact=f"{req.id} -> {req.target_ref}",
        vintage_id="VINTAGE-DEMO-2026-12-08",
        payload={
            "request_id": req.id,
            "type": req.type,
            "decision": payload.decision,
            "rationale": payload.rationale,
            "actor_email": actor_email,
        },
    )

    db.commit()
    db.refresh(req)
    return req
