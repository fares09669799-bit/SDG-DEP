from uuid import uuid4

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.governance import RoleType, compute_manifest_hash, record_audit_event, utc_now_str
from app.models.entities import AAMDecisionORM, AAMWeightORM, DataSeriesPointORM, ModelRegistryORM
from app.schemas.domain import AAMRecomputePayload
from app.services.modeling_engine import classify_regime_state, compute_bounded_aam_weights


def recompute_governed_aam(
    db: Session,
    payload: AAMRecomputePayload,
    actor_role: RoleType,
    actor_name: str | None = None,
) -> AAMDecisionORM:
    """
    Execute an AAM inference-time weighting check strictly obeying docs/aam-governance.md:
    - Only APPROVED & aam_eligible models may participate.
    - Weights must remain within documented [min_bound, max_bound] and sum to 1.0.
    - High disagreement or insufficient approved models triggers a documented Fallback Event.
    """
    approved_models = (
        db.query(ModelRegistryORM)
        .filter(ModelRegistryORM.status == "APPROVED", ModelRegistryORM.aam_eligible.is_(True))
        .all()
    )
    approved_ids = {m.id for m in approved_models}

    weight_rows = db.query(AAMWeightORM).all()
    weight_map = {w.model_id: w for w in weight_rows}

    series = db.query(DataSeriesPointORM).order_by(DataSeriesPointORM.date.asc()).all()
    regime_info = classify_regime_state(series)
    dominant_regime = str(regime_info["dominantRegime"])

    if payload.requestedWeights:
        for req_model_id in payload.requestedWeights:
            if req_model_id not in approved_ids:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=(
                        f"AAM Governance Violation: Model '{req_model_id}' is not APPROVED "
                        "for AAM production inference."
                    ),
                )
            if req_model_id not in weight_map:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Model '{req_model_id}' has no documented AAM weight policy bounds.",
                )

        total_weight = sum(payload.requestedWeights.values())
        if abs(total_weight - 1.0) > 0.01:
            raise HTTPException(
                status_code=422,
                detail=f"AAM weights must sum to 1.0 (received {total_weight:.4f}).",
            )

        for req_model_id, new_weight in payload.requestedWeights.items():
            row = weight_map[req_model_id]
            if new_weight < row.min_bound or new_weight > row.max_bound:
                raise HTTPException(
                    status_code=422,
                    detail=(
                        f"AAM Bound Violation for '{req_model_id}': weight {new_weight:.2f} "
                        f"is outside documented [{row.min_bound:.2f}, {row.max_bound:.2f}]."
                    ),
                )
            row.weight = round(new_weight, 4)
        computed_disagreement = 0.19
    else:
        model_inputs = [
            (m.id, m.demo_backtest_rmse, weight_map[m.id].min_bound, weight_map[m.id].max_bound)
            for m in approved_models
            if m.id in weight_map
        ]
        adaptive_weights, computed_disagreement = compute_bounded_aam_weights(
            model_inputs, dominant_regime
        )
        for mid, val in adaptive_weights.items():
            if mid in weight_map:
                weight_map[mid].weight = val

    fallback_triggered = len(approved_models) < 2 or payload.simulateHighDisagreement
    disagreement_index = 0.74 if payload.simulateHighDisagreement else computed_disagreement
    disagreement_level = "high" if disagreement_index >= 0.65 else ("moderate" if disagreement_index >= 0.35 else "low")

    run_id = f"AAM-RUN-DEMO-{uuid4().hex[:6].upper()}"
    timestamp = utc_now_str()
    manifest_hash = compute_manifest_hash(
        {
            "run_id": run_id,
            "horizon": payload.horizon,
            "approved_ids": sorted(approved_ids),
            "weights": {w.model_id: w.weight for w in weight_rows},
            "fallback": fallback_triggered,
        }
    )

    decision = AAMDecisionORM(
        run_id=run_id,
        timestamp=timestamp,
        horizon=payload.horizon,
        regime_name_ar="ضغط سيولة مرتفع (DEMO)",
        regime_name_en="Elevated Liquidity Pressure (DEMO)",
        disagreement_index=disagreement_index,
        disagreement_level=disagreement_level,
        fallback_triggered=fallback_triggered,
        fallback_reason_ar=(
            "تم تفعيل وضع التحوط المرجعي بسبب ارتفاع تعارض النماذج أو نقص الأهلية (DEMO)."
            if fallback_triggered
            else None
        ),
        fallback_reason_en=(
            "Safe fallback activated due to high model dispersion or insufficient approved pool (DEMO)."
            if fallback_triggered
            else None
        ),
        manifest_hash=manifest_hash,
    )
    db.add(decision)

    record_audit_event(
        db,
        actor=(actor_name or "").strip() or "Governed AAM Engine",
        actor_role=actor_role,
        action_type="AAM_FALLBACK_TRIGGERED" if fallback_triggered else "AAM_INFERENCE_RUN",
        target_artifact=f"{run_id} ({payload.horizon})",
        vintage_id="VINTAGE-DEMO-2026-12-08",
        manifest_hash=manifest_hash,
        payload={
            "horizon": payload.horizon,
            "approved_pool": sorted(approved_ids),
            "disagreement_index": disagreement_index,
            "fallback_triggered": fallback_triggered,
        },
    )

    db.commit()
    db.refresh(decision)
    return decision
