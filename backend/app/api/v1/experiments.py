from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.governance import RoleType, record_audit_event, require_roles, utc_now_str
from app.models.entities import ApprovalRequestORM, DataSeriesPointORM, ExperimentRunORM
from app.schemas.domain import ApprovalRequestItemDTO, ExperimentCreatePayload, ExperimentRunDTO
from app.services.modeling_engine import run_rolling_backtest

router = APIRouter(prefix="/experiments", tags=["Training & Experiments (Isolated Sandbox)"])


def _to_exp_dto(e: ExperimentRunORM) -> ExperimentRunDTO:
    return ExperimentRunDTO(
        id=e.id,
        name=e.name,
        family=e.family,
        targetHorizon=e.target_horizon,  # type: ignore[arg-type]
        vintageId=e.vintage_id,
        status=e.status,  # type: ignore[arg-type]
        demoErrorMetric=e.demo_error_metric,
        submittedForApproval=e.submitted_for_approval,
        author=e.author,
        createdAt=e.created_at,
    )


@router.get("", response_model=list[ExperimentRunDTO])
def list_experiments(
    db: Session = Depends(get_db),
    _role: RoleType = Depends(require_roles("principal", "analyst")),
):
    rows = db.query(ExperimentRunORM).order_by(ExperimentRunORM.created_at.desc()).all()
    return [_to_exp_dto(r) for r in rows]


@router.post("", response_model=ExperimentRunDTO, status_code=status.HTTP_201_CREATED)
def create_experiment(
    payload: ExperimentCreatePayload,
    db: Session = Depends(get_db),
    role: RoleType = Depends(require_roles("principal", "analyst")),
):
    series = db.query(DataSeriesPointORM).order_by(DataSeriesPointORM.date.asc()).all()
    backtest = run_rolling_backtest(series, payload.family, payload.targetHorizon)

    exp = ExperimentRunORM(
        id=f"EXP-DEMO-{uuid4().hex[:5].upper()}",
        name=payload.name,
        family=payload.family,
        target_horizon=payload.targetHorizon,
        vintage_id=payload.vintageId,
        status="COMPLETED",
        demo_error_metric=backtest["rmse"],
        submitted_for_approval=False,
        author="Principal Researcher" if role == "principal" else "Research Analyst",
        created_at=utc_now_str(),
    )
    db.add(exp)
    record_audit_event(
        db,
        actor=exp.author,
        actor_role=role,
        action_type="EXPERIMENT_BACKTEST_SANDBOX",
        target_artifact=f"{exp.id} ({exp.name})",
        vintage_id=exp.vintage_id,
        payload={"horizon": exp.target_horizon, "isolated": True, **backtest},
    )
    db.commit()
    db.refresh(exp)
    return _to_exp_dto(exp)


@router.post("/{exp_id}/submit", response_model=ApprovalRequestItemDTO)
def submit_experiment_for_approval(
    exp_id: str,
    db: Session = Depends(get_db),
    role: RoleType = Depends(require_roles("principal", "analyst")),
):
    """
    Submits an isolated experiment to the Human Approval Center.
    Never promotes directly to Model Registry or AAM!
    """
    exp = db.query(ExperimentRunORM).filter(ExperimentRunORM.id == exp_id).first()
    if exp is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Experiment not found.")
    if exp.status != "COMPLETED":
        raise HTTPException(
            status_code=422,
            detail="Only COMPLETED experiments may be submitted for Principal Researcher review.",
        )

    exp.submitted_for_approval = True
    req = ApprovalRequestORM(
        id=f"APR-DEMO-{uuid4().hex[:5].upper()}",
        type="MODEL_PROMOTION",
        title_ar=f"طلب اعتماد تجربة {exp.name} (DEMO)",
        title_en=f"Candidate Approval Request: {exp.name} (DEMO)",
        target_ref=f"{exp.id} / {exp.family}",
        target_entity_id=None,
        submitted_by="Principal Researcher" if role == "principal" else "Research Analyst",
        submitted_at=utc_now_str(),
        status="PENDING",
        checklist_completed=True,
        summary_ar="مقدم من مساحة التجارب المعزولة للمراجعة البشرية.",
        summary_en="Submitted from isolated sandbox for Principal Researcher evaluation.",
    )
    db.add(req)
    record_audit_event(
        db,
        actor=req.submitted_by,
        actor_role=role,
        action_type="APPROVAL_REQUEST_SUBMITTED",
        target_artifact=f"{req.id} <- {exp.id}",
        vintage_id=exp.vintage_id,
        payload={"experiment_id": exp.id},
    )
    db.commit()
    db.refresh(req)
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
