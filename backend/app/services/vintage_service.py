from uuid import uuid4

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.governance import RoleType, record_audit_event, utc_now_str
from app.models.entities import (
    DataQualityMetricORM,
    DataSeriesPointORM,
    DatasetVersionORM,
)


def compute_vintage_diff(db: Session, vintage_a: str, vintage_b: str) -> dict[str, object]:
    """Compare two data vintages without mutating or erasing prior snapshots."""
    ver_a = db.query(DatasetVersionORM).filter(DatasetVersionORM.vintage_id == vintage_a).first()
    ver_b = db.query(DatasetVersionORM).filter(DatasetVersionORM.vintage_id == vintage_b).first()
    if ver_a is None or ver_b is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"One or both vintages not found ({vintage_a}, {vintage_b}).",
        )

    rows_a = {
        r.date: r
        for r in db.query(DataSeriesPointORM)
        .filter(DataSeriesPointORM.vintage_id == vintage_a)
        .all()
    }
    rows_b = {
        r.date: r
        for r in db.query(DataSeriesPointORM)
        .filter(DataSeriesPointORM.vintage_id == vintage_b)
        .all()
    }

    all_dates = sorted(set(rows_a.keys()) | set(rows_b.keys()))
    changes: list[dict[str, object]] = []
    for d in all_dates:
        a = rows_a.get(d)
        b = rows_b.get(d)
        if a and not b:
            changes.append({"date": d, "changeType": "ONLY_IN_A", "parallelA": a.parallel_rate, "parallelB": None})
        elif b and not a:
            changes.append({"date": d, "changeType": "ADDED_IN_B", "parallelA": None, "parallelB": b.parallel_rate})
        elif a and b and (a.parallel_rate != b.parallel_rate or a.official_rate != b.official_rate or a.epistemic != b.epistemic):
            changes.append(
                {
                    "date": d,
                    "changeType": "REVISED",
                    "parallelA": a.parallel_rate,
                    "parallelB": b.parallel_rate,
                    "epistemicA": a.epistemic,
                    "epistemicB": b.epistemic,
                }
            )

    return {
        "vintageA": vintage_a,
        "vintageB": vintage_b,
        "observedDeltaPct": round(ver_b.observed_pct - ver_a.observed_pct, 2),
        "estimatedDeltaPct": round(ver_b.estimated_pct - ver_a.estimated_pct, 2),
        "revisedCountDelta": ver_b.revised_records - ver_a.revised_records,
        "readinessA": ver_a.readiness_status,
        "readinessB": ver_b.readiness_status,
        "recordChanges": changes,
    }


def evaluate_readiness_gate(db: Session) -> dict[str, object]:
    """Check whether critical series pass Data Quality readiness before inference."""
    metrics = db.query(DataQualityMetricORM).all()
    blocked = [m for m in metrics if m.readiness_gate == "blocked"]
    warnings = [m for m in metrics if m.readiness_gate == "warning"]
    critical_blocked = [m for m in blocked if "Official" in m.series_name_en or "Parallel" in m.series_name_en]

    overall_status = "blocked" if critical_blocked else ("warning" if (blocked or warnings) else "pass")
    return {
        "overallStatus": overall_status,
        "criticalBlockedCount": len(critical_blocked),
        "warningCount": len(warnings),
        "nonCriticalBlockedCount": len(blocked) - len(critical_blocked),
        "canRunForecast": len(critical_blocked) == 0,
    }


def create_vintage_snapshot(
    db: Session,
    *,
    notes_ar: str,
    notes_en: str,
    actor_role: RoleType,
    actor_name: str | None = None,
) -> DatasetVersionORM:
    """Seal a new immutable Data Vintage snapshot based on current series classifications."""
    all_points = db.query(DataSeriesPointORM).all()
    total = max(len(all_points), 1)
    obs_count = sum(1 for p in all_points if p.epistemic == "observed")
    est_count = sum(1 for p in all_points if p.epistemic == "estimated")
    der_count = sum(1 for p in all_points if p.epistemic == "derived")
    rev_count = sum(1 for p in all_points if p.epistemic == "revised")

    gate = evaluate_readiness_gate(db)
    vintage_id = f"VINTAGE-DEMO-{uuid4().hex[:6].upper()}"
    snap = DatasetVersionORM(
        vintage_id=vintage_id,
        created_at=utc_now_str(),
        observed_pct=round((obs_count / total) * 100.0, 1),
        estimated_pct=round((est_count / total) * 100.0, 1),
        derived_pct=round((der_count / total) * 100.0, 1),
        revised_records=rev_count,
        readiness_status=str(gate["overallStatus"]),
        notes_ar=notes_ar,
        notes_en=notes_en,
    )
    db.add(snap)

    record_audit_event(
        db,
        actor=(actor_name or "").strip() or (
            "Principal Researcher" if actor_role == "principal" else "Research Analyst"
        ),
        actor_role=actor_role,
        action_type="VINTAGE_SNAPSHOT_SEALED",
        target_artifact=vintage_id,
        vintage_id=vintage_id,
        payload={"total_points": len(all_points), "readiness": gate["overallStatus"]},
    )
    db.commit()
    db.refresh(snap)
    return snap
