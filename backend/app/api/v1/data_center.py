import json

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.governance import RoleType, record_audit_event, require_roles
from app.models.entities import (
    DataQualityMetricORM,
    DataSeriesPointORM,
    DataSourceORM,
    DatasetVersionORM,
)
from app.schemas.domain import (
    ConfirmedEventCreatePayload,
    DataQualityMetricDTO,
    DataSeriesPointDTO,
    DataSourceItemDTO,
    DatasetVersionItemDTO,
)

router = APIRouter(prefix="/data", tags=["Data Intelligence & Quality"])


@router.get("/bundle")
def get_data_bundle(db: Session = Depends(get_db)):
    sources = db.query(DataSourceORM).all()
    versions = db.query(DatasetVersionORM).order_by(DatasetVersionORM.created_at.desc()).all()
    observations = db.query(DataSeriesPointORM).order_by(DataSeriesPointORM.date.asc()).all()

    return {
        "sources": [
            DataSourceItemDTO(
                id=s.id,
                nameAr=s.name_ar,
                nameEn=s.name_en,
                category=s.category,  # type: ignore[arg-type]
                frequency=s.frequency,  # type: ignore[arg-type]
                reliabilityTier=s.reliability_tier,  # type: ignore[arg-type]
                lastUpdated=s.last_updated,
                completenessPct=s.completeness_pct,
                epistemicMix=json.loads(s.epistemic_mix_json),
                isDemo=s.is_demo,
            )
            for s in sources
        ],
        "versions": [
            DatasetVersionItemDTO(
                vintageId=v.vintage_id,
                createdAt=v.created_at,
                observedPct=v.observed_pct,
                estimatedPct=v.estimated_pct,
                derivedPct=v.derived_pct,
                revisedRecords=v.revised_records,
                readinessStatus=v.readiness_status,  # type: ignore[arg-type]
                notesAr=v.notes_ar,
                notesEn=v.notes_en,
            )
            for v in versions
        ],
        "observations": [
            DataSeriesPointDTO(
                date=o.date,
                officialRate=o.official_rate,
                parallelRate=o.parallel_rate,
                spreadPct=o.spread_pct,
                epistemic=o.epistemic,  # type: ignore[arg-type]
                vintageId=o.vintage_id,
                eventNote=o.event_note,
            )
            for o in observations
        ],
    }


@router.get("/quality", response_model=list[DataQualityMetricDTO])
def get_data_quality(db: Session = Depends(get_db)):
    rows = db.query(DataQualityMetricORM).all()
    return [
        DataQualityMetricDTO(
            id=r.id,
            seriesNameAr=r.series_name_ar,
            seriesNameEn=r.series_name_en,
            completenessPct=r.completeness_pct,
            stalenessHours=r.staleness_hours,
            imputationRatioPct=r.imputation_ratio_pct,
            anomalyCount=r.anomaly_count,
            readinessGate=r.readiness_gate,  # type: ignore[arg-type]
            lastChecked=r.last_checked,
        )
        for r in rows
    ]


@router.post("/events", response_model=DataSeriesPointDTO, status_code=status.HTTP_201_CREATED)
def add_confirmed_event_observation(
    payload: ConfirmedEventCreatePayload,
    db: Session = Depends(get_db),
    role: RoleType = Depends(require_roles("principal", "analyst")),
):
    spread_pct = round(((payload.parallelRate - payload.officialRate) / payload.officialRate) * 100.0, 1)
    row = DataSeriesPointORM(
        date=payload.date,
        official_rate=payload.officialRate,
        parallel_rate=payload.parallelRate,
        spread_pct=spread_pct,
        epistemic=payload.epistemic,
        vintage_id=payload.vintageId,
        event_note=payload.eventNote,
    )
    db.add(row)
    record_audit_event(
        db,
        actor="Principal Researcher" if role == "principal" else "Research Analyst",
        actor_role=role,
        action_type="CONFIRMED_EVENT_TAGGED",
        target_artifact=f"{payload.date} ({payload.epistemic})",
        vintage_id=payload.vintageId,
        payload={"eventNote": payload.eventNote, "spreadPct": spread_pct},
    )
    db.commit()
    db.refresh(row)
    return DataSeriesPointDTO(
        date=row.date,
        officialRate=row.official_rate,
        parallelRate=row.parallel_rate,
        spreadPct=row.spread_pct,
        epistemic=row.epistemic,  # type: ignore[arg-type]
        vintageId=row.vintage_id,
        eventNote=row.event_note,
    )
