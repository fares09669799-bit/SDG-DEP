from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.governance import RoleType, get_role_context
from app.models.entities import AuditEventORM, ResearchReportORM
from app.schemas.domain import AuditEventItemDTO, ResearchReportItemDTO

router = APIRouter(tags=["Audit & Research Reports"])


@router.get("/audit", response_model=list[AuditEventItemDTO])
def list_audit_events(db: Session = Depends(get_db)):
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
def verify_reproducibility_manifest(manifest_hash: str, db: Session = Depends(get_db)):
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
