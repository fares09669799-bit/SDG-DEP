import math
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.governance import RoleType, compute_manifest_hash, record_audit_event, utc_now_str
from app.models.entities import (
    AAMWeightORM,
    DataSeriesPointORM,
    ForecastHorizonSummaryORM,
    ForecastSeriesPointORM,
    ModelRegistryORM,
)
from app.services.modeling_engine import classify_regime_state, compute_bounded_aam_weights
from app.services.vintage_service import evaluate_readiness_gate

HORIZON_STEP_LABELS: dict[str, list[tuple[str, float]]] = {
    "7d": [("+2d", 0.3), ("+4d", 0.6), ("+7d", 1.0)],
    "30d": [("+10d", 0.33), ("+20d", 0.66), ("+30d", 1.0)],
    "90d": [("+30d", 0.33), ("+60d", 0.66), ("+90d", 1.0)],
    "6-12m": [("+3m", 0.25), ("+6m (Exp)", 0.5), ("+12m (Exp)", 1.0)],
}

HORIZON_DRIFT_BASE: dict[str, float] = {
    "7d": 0.011,
    "30d": 0.036,
    "90d": 0.088,
    "6-12m": 0.186,
}

HORIZON_SIGMA_BASE: dict[str, float] = {
    "7d": 1.6,
    "30d": 3.8,
    "90d": 7.4,
    "6-12m": 16.5,
}


def run_governed_forecast(
    db: Session,
    *,
    horizon: str,
    vintage_id: str,
    actor_role: RoleType,
    actor_name: str | None = None,
    override_shock_pct: float = 0.0,
) -> dict[str, object]:
    """
    Execute a governed multi-horizon forecast run:
    1. Enforce Data Quality Readiness Gate (blocks if critical official/parallel series blocked).
    2. Restrict ensemble exclusively to APPROVED & aam_eligible models.
    3. Compute uncertainty intervals & severe devaluation tail probability.
    4. Persist outputs and record a deterministic Reproducibility Manifest in Audit Center.
    """
    if horizon not in HORIZON_STEP_LABELS:
        raise HTTPException(status_code=400, detail=f"Unsupported forecast horizon: {horizon}")

    gate = evaluate_readiness_gate(db)
    if not gate["canRunForecast"]:
        raise HTTPException(
            status_code=422,
            detail="Data Quality Readiness Gate blocked critical forecast inputs.",
        )

    series = db.query(DataSeriesPointORM).order_by(DataSeriesPointORM.date.asc()).all()
    if len(series) < 3:
        raise HTTPException(status_code=422, detail="Insufficient historical series for forecast run.")

    regime_info = classify_regime_state(series)
    dominant_regime = str(regime_info["dominantRegime"])

    approved_models = (
        db.query(ModelRegistryORM)
        .filter(ModelRegistryORM.status == "APPROVED", ModelRegistryORM.aam_eligible.is_(True))
        .all()
    )
    if not approved_models:
        raise HTTPException(status_code=422, detail="No APPROVED models available in Registry.")

    weight_rows = {w.model_id: w for w in db.query(AAMWeightORM).all()}
    model_inputs = [
        (
            m.id,
            m.demo_backtest_rmse,
            weight_rows[m.id].min_bound if m.id in weight_rows else 0.1,
            weight_rows[m.id].max_bound if m.id in weight_rows else 0.6,
        )
        for m in approved_models
        if m.id in weight_rows
    ]
    weights, disagreement = compute_bounded_aam_weights(model_inputs, dominant_regime)
    for mid, val in weights.items():
        if mid in weight_rows:
            weight_rows[mid].weight = val

    latest_parallel = series[-1].parallel_rate
    drift = HORIZON_DRIFT_BASE[horizon] * (1.0 + override_shock_pct / 100.0)
    if dominant_regime == "shock":
        drift *= 1.18
    elif dominant_regime == "calm":
        drift *= 0.85

    sigma = HORIZON_SIGMA_BASE[horizon] * (1.0 + disagreement * 0.45)
    median_end = round(latest_parallel * (1.0 + drift), 1)
    lower80 = round(median_end - 1.28 * sigma, 1)
    upper80 = round(median_end + 1.28 * sigma, 1)
    lower95 = round(median_end - 1.96 * sigma, 1)
    upper95 = round(median_end + 1.96 * sigma, 1)

    # Severe devaluation tail risk metric (DEMO quantitative heuristic)
    risk_pct = round(min(95.0, max(5.0, (drift * 290.0) + (float(regime_info["shockProb"]) * 38.0))), 1)
    warning_status = "severe" if risk_pct >= 50.0 else ("elevated" if risk_pct >= 30.0 else "normal")
    maturity = "validated" if horizon in ("7d", "30d") else "experimental"

    summary = db.query(ForecastHorizonSummaryORM).filter(ForecastHorizonSummaryORM.horizon == horizon).first()
    if summary:
        summary.demo_median_rate = median_end
        summary.demo_lower_80 = lower80
        summary.demo_upper_80 = upper80
        summary.demo_lower_95 = lower95
        summary.demo_upper_95 = upper95
        summary.devaluation_risk_pct = risk_pct
        summary.warning_status = warning_status
        summary.threshold_maturity = maturity

    # Rebuild forecast series points for this horizon preserving historical observations
    db.query(ForecastSeriesPointORM).filter(ForecastSeriesPointORM.horizon == horizon).delete()
    hist_slice = series[-4:]
    seq = 0
    for idx, pt in enumerate(hist_slice):
        label = "T0" if idx == len(hist_slice) - 1 else f"T-{len(hist_slice) - 1 - idx}"
        db.add(
            ForecastSeriesPointORM(
                horizon=horizon,
                seq_order=seq,
                step_label=label,
                kind="historical",
                epistemic=pt.epistemic,
                historical_rate=pt.parallel_rate,
            )
        )
        seq += 1

    for step_label, frac in HORIZON_STEP_LABELS[horizon]:
        step_med = round(latest_parallel + (median_end - latest_parallel) * frac, 1)
        step_sig = sigma * math.sqrt(frac)
        db.add(
            ForecastSeriesPointORM(
                horizon=horizon,
                seq_order=seq,
                step_label=step_label,
                kind="forecast",
                epistemic="derived",
                demo_median=step_med,
                demo_lower_80=round(step_med - 1.28 * step_sig, 1),
                demo_upper_80=round(step_med + 1.28 * step_sig, 1),
                demo_lower_95=round(step_med - 1.96 * step_sig, 1),
                demo_upper_95=round(step_med + 1.96 * step_sig, 1),
            )
        )
        seq += 1

    run_id = f"FCST-DEMO-{uuid4().hex[:6].upper()}"
    manifest_hash = compute_manifest_hash(
        {
            "run_id": run_id,
            "horizon": horizon,
            "vintage_id": vintage_id,
            "weights": weights,
            "median_end": median_end,
            "risk_pct": risk_pct,
        }
    )

    record_audit_event(
        db,
        actor=(actor_name or "").strip() or "Governed Forecast Engine",
        actor_role=actor_role,
        action_type="FORECAST_RUN_EXECUTED",
        target_artifact=f"{run_id} ({horizon})",
        vintage_id=vintage_id,
        manifest_hash=manifest_hash,
        payload={
            "horizon": horizon,
            "dominant_regime": dominant_regime,
            "median_end": median_end,
            "warning_status": warning_status,
            "threshold_maturity": maturity,
            "weights": weights,
        },
    )
    db.commit()

    return {
        "runId": run_id,
        "timestamp": utc_now_str(),
        "horizon": horizon,
        "isExploratory": horizon == "6-12m",
        "dominantRegime": dominant_regime,
        "demoMedianRate": median_end,
        "devaluationRiskPct": risk_pct,
        "warningStatus": warning_status,
        "thresholdMaturity": maturity,
        "disagreementIndex": disagreement,
        "manifestHash": manifest_hash,
        "isDemo": True,
    }
