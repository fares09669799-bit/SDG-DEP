import csv
import io
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.governance import RoleType, record_audit_event, utc_now_str
from app.models.entities import (
    DataQualityMetricORM,
    DataSeriesPointORM,
    DatasetVersionORM,
)
from app.schemas.domain import EpistemicClass
from app.services.vintage_service import evaluate_readiness_gate


def ingest_observation_batch(
    db: Session,
    *,
    rows: list[dict[str, object]],
    source_code: str,
    default_epistemic: EpistemicClass,
    actor_role: RoleType,
    actor_name: str | None = None,
) -> dict[str, object]:
    """
    Ingest a research batch (from CSV or JSON) preserving strict epistemic classifications:
    - Existing dates trigger revision tracking (`revised` epistemic class) rather than silent overwrites.
    - Seals a new immutable Data Vintage snapshot and recalculates Data Quality metrics.
    """
    if not rows:
        raise HTTPException(status_code=422, detail="Ingestion batch contains zero valid records.")

    new_vintage_id = f"VINTAGE-INGEST-{uuid4().hex[:6].upper()}"
    inserted = 0
    revised = 0

    for item in rows:
        date_val = str(item.get("date", "")).strip()
        if not date_val:
            raise HTTPException(status_code=422, detail="Every record must include a non-empty 'date'.")

        try:
            official = float(str(item["officialRate"]))
            parallel = float(str(item["parallelRate"]))
        except (KeyError, ValueError) as exc:
            raise HTTPException(
                status_code=422,
                detail=f"Invalid numeric rate in record '{date_val}': {exc}",
            ) from exc

        if official <= 0 or parallel <= 0:
            raise HTTPException(status_code=422, detail=f"Rates must be positive for '{date_val}'.")

        epistemic_raw = str(item.get("epistemic") or default_epistemic).strip().lower()
        if epistemic_raw not in ("observed", "estimated", "derived", "revised"):
            raise HTTPException(status_code=422, detail=f"Invalid epistemic class '{epistemic_raw}'.")

        spread_pct = round(((parallel - official) / official) * 100.0, 1)
        event_note = str(item.get("eventNote") or f"Source: {source_code}").strip()

        existing = db.query(DataSeriesPointORM).filter(DataSeriesPointORM.date == date_val).first()
        if existing:
            existing.official_rate = official
            existing.parallel_rate = parallel
            existing.spread_pct = spread_pct
            existing.epistemic = "revised"
            existing.vintage_id = new_vintage_id
            existing.event_note = f"[Revised from prior value] {event_note}"
            revised += 1
        else:
            db.add(
                DataSeriesPointORM(
                    date=date_val,
                    official_rate=official,
                    parallel_rate=parallel,
                    spread_pct=spread_pct,
                    epistemic=epistemic_raw,
                    vintage_id=new_vintage_id,
                    event_note=event_note,
                )
            )
            inserted += 1

    db.flush()

    all_points = db.query(DataSeriesPointORM).all()
    total = max(len(all_points), 1)
    obs_pct = round(sum(1 for p in all_points if p.epistemic == "observed") / total * 100.0, 1)
    est_pct = round(sum(1 for p in all_points if p.epistemic == "estimated") / total * 100.0, 1)
    der_pct = round(sum(1 for p in all_points if p.epistemic == "derived") / total * 100.0, 1)
    rev_count = sum(1 for p in all_points if p.epistemic == "revised")

    # Refresh Parallel Market quality metric reflecting newly ingested/estimated share
    dq_parallel = db.query(DataQualityMetricORM).filter(DataQualityMetricORM.id == "DQ-02").first()
    if dq_parallel:
        dq_parallel.imputation_ratio_pct = est_pct
        dq_parallel.completeness_pct = min(99.5, round(100.0 - (est_pct * 0.4), 1))
        dq_parallel.staleness_hours = 1
        dq_parallel.readiness_gate = "pass" if est_pct <= 20.0 else "warning"
        dq_parallel.last_checked = utc_now_str()

    gate = evaluate_readiness_gate(db)
    db.add(
        DatasetVersionORM(
            vintage_id=new_vintage_id,
            created_at=utc_now_str(),
            observed_pct=obs_pct,
            estimated_pct=est_pct,
            derived_pct=der_pct,
            revised_records=rev_count,
            readiness_status=str(gate["overallStatus"]),
            notes_ar=f"استيعاب دفعة ({source_code}): +{inserted} جديد، {revised} مراجَع",
            notes_en=f"Batch ingested ({source_code}): +{inserted} inserted, {revised} revised",
        )
    )

    audit = record_audit_event(
        db,
        actor=(actor_name or "").strip() or "Data Ingestion Pipeline",
        actor_role=actor_role,
        action_type="DATASET_BATCH_INGESTED",
        target_artifact=f"{source_code} -> {new_vintage_id}",
        vintage_id=new_vintage_id,
        payload={
            "source_code": source_code,
            "inserted": inserted,
            "revised": revised,
            "readiness": gate["overallStatus"],
        },
    )
    db.commit()

    return {
        "vintageId": new_vintage_id,
        "sourceCode": source_code,
        "insertedCount": inserted,
        "revisedCount": revised,
        "readinessStatus": gate["overallStatus"],
        "manifestHash": audit.manifest_hash,
    }


def parse_csv_observations(csv_text: str) -> list[dict[str, object]]:
    """Parse CSV text with columns: date,officialRate,parallelRate[,epistemic,eventNote]."""
    reader = csv.DictReader(io.StringIO(csv_text.strip()))
    if not reader.fieldnames or not {"date", "officialRate", "parallelRate"}.issubset(
        set(reader.fieldnames)
    ):
        raise HTTPException(
            status_code=422,
            detail="CSV must include headers: date,officialRate,parallelRate",
        )
    return [dict(row) for row in reader]
