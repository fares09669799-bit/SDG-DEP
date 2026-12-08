from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.governance import (
    ActorContext,
    RoleType,
    get_role_context,
    require_actor,
    require_roles,
)
from app.models.entities import AuditEventORM, ResearchReportORM
from app.schemas.domain import (
    ApprovalRequestItemDTO,
    AuditEventItemDTO,
    ReportCreatePayload,
    ResearchReportItemDTO,
)
from app.services.report_service import (
    build_report_manifest_bundle,
    create_report_draft,
    render_report_document,
    submit_report_for_publication,
)

router = APIRouter(tags=["Audit & Research Reports"])


@router.get("/audit", response_model=list[AuditEventItemDTO])
def list_audit_events(
    db: Session = Depends(get_db),
    _role: RoleType = Depends(require_roles("principal", "analyst")),
):
    rows = db.query(AuditEventORM).order_by(AuditEventORM.timestamp.desc()).all()
    return [
        AuditEventItemDTO(
            id=r.id,
            timestamp=r.timestamp,
            actor=r.actor,
            actorRole=r.actor_role,  # type: ignore[arg-type]
            actionType=r.action_type,
            targetArtifact=r.target_artifact,
            vintageId=r.vintage_id,
            manifestHash=r.manifest_hash,
            integrityVerified=r.integrity_verified,
        )
        for r in rows
    ]


@router.get("/audit/verify/{manifest_hash}")
def verify_reproducibility_manifest(
    manifest_hash: str,
    db: Session = Depends(get_db),
    _role: RoleType = Depends(require_roles("principal", "analyst")),
):
    row = db.query(AuditEventORM).filter(AuditEventORM.manifest_hash == manifest_hash).first()
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Manifest hash '{manifest_hash}' not found in immutable audit store.",
        )
    return {
        "manifestHash": row.manifest_hash,
        "auditEventId": row.id,
        "actionType": row.action_type,
        "vintageId": row.vintage_id,
        "integrityVerified": row.integrity_verified,
        "timestamp": row.timestamp,
    }


@router.get("/reports", response_model=list[ResearchReportItemDTO])
def list_research_reports(
    db: Session = Depends(get_db),
    role: RoleType = Depends(get_role_context),
):
    query = db.query(ResearchReportORM)
    if role == "viewer":
        query = query.filter(ResearchReportORM.status == "PUBLISHED")
    rows = query.order_by(ResearchReportORM.published_at.desc()).all()
    return [
        ResearchReportItemDTO(
            id=r.id,
            titleAr=r.title_ar,
            titleEn=r.title_en,
            type=r.type,  # type: ignore[arg-type]
            status=r.status,  # type: ignore[arg-type]
            author=r.author,
            approvedBy=r.approved_by,
            publishedAt=r.published_at,
            vintageId=r.vintage_id,
            manifestHash=r.manifest_hash,
        )
        for r in rows
    ]


@router.post("/reports", response_model=ResearchReportItemDTO, status_code=status.HTTP_201_CREATED)
def create_research_report_draft(
    payload: ReportCreatePayload,
    db: Session = Depends(get_db),
    actor: ActorContext = Depends(require_actor("principal", "analyst")),
):
    rep = create_report_draft(
        db,
        title_ar=payload.titleAr,
        title_en=payload.titleEn,
        report_type=payload.type,
        vintage_id=payload.vintageId,
        actor_role=actor.role,
        actor_name=actor.full_name,
    )
    return ResearchReportItemDTO(
        id=rep.id,
        titleAr=rep.title_ar,
        titleEn=rep.title_en,
        type=rep.type,  # type: ignore[arg-type]
        status=rep.status,  # type: ignore[arg-type]
        author=rep.author,
        approvedBy=rep.approved_by,
        publishedAt=rep.published_at,
        vintageId=rep.vintage_id,
        manifestHash=rep.manifest_hash,
    )


@router.post("/reports/{report_id}/submit", response_model=ApprovalRequestItemDTO)
def submit_research_report(
    report_id: str,
    db: Session = Depends(get_db),
    actor: ActorContext = Depends(require_actor("principal", "analyst")),
):
    req = submit_report_for_publication(
        db,
        report_id=report_id,
        actor_role=actor.role,
        actor_name=actor.full_name,
    )
    return ApprovalRequestItemDTO(
        id=req.id,
        type=req.type,  # type: ignore[arg-type]
        titleAr=req.title_ar,
        titleEn=req.title_en,
        targetRef=req.target_ref,
        submittedBy=req.submitted_by,
        submittedAt=req.submitted_at,
        status=req.status,  # type: ignore[arg-type]
        checklistCompleted=req.checklist_completed,
        summaryAr=req.summary_ar,
        summaryEn=req.summary_en,
    )


@router.get("/reports/{report_id}/manifest")
def export_report_manifest(
    report_id: str,
    db: Session = Depends(get_db),
    role: RoleType = Depends(get_role_context),
):
    return build_report_manifest_bundle(db, report_id, actor_role=role)


@router.get("/reports/{report_id}/export")
def export_formatted_report(
    report_id: str,
    format: str = "markdown",
    db: Session = Depends(get_db),
    role: RoleType = Depends(get_role_context),
):
    if format not in ("markdown", "latex"):
        raise HTTPException(status_code=400, detail="Unsupported format. Use markdown or latex.")
    return render_report_document(db, report_id, format, actor_role=role)
