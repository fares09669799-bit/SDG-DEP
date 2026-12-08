from fastapi.testclient import TestClient


def test_health_and_demo_mode(client: TestClient):
    res = client.get("/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["demoMode"] is True


def test_core_read_endpoints_and_epistemic_classification(client: TestClient):
    dash = client.get("/api/v1/dashboard/overview")
    assert dash.status_code == 200
    assert dash.json()["isDemo"] is True
    assert len(dash.json()["series"]) >= 6

    data_bundle = client.get("/api/v1/data/bundle")
    assert data_bundle.status_code == 200
    epistemic_classes = {o["epistemic"] for o in data_bundle.json()["observations"]}
    assert {"observed", "estimated", "derived", "revised"}.issubset(epistemic_classes)

    quality = client.get("/api/v1/data/quality")
    assert quality.status_code == 200
    assert len(quality.json()) >= 4

    regimes = client.get("/api/v1/regimes/timeline")
    assert regimes.status_code == 200
    assert len(regimes.json()) >= 6

    pred_exp = client.get("/api/v1/predictions/6-12m")
    assert pred_exp.status_code == 200
    assert pred_exp.json()["isDemo"] is True
    assert any(s["horizon"] == "6-12m" and s["isExploratory"] for s in pred_exp.json()["summaries"])


def test_rbac_viewer_isolation_and_analyst_approval_block(client: TestClient):
    # Viewer cannot access isolated experimental training sandbox
    res_exp = client.get("/api/v1/experiments", headers={"X-SDG-Role": "viewer"})
    assert res_exp.status_code == 403

    # Viewer only sees APPROVED models and PUBLISHED reports
    res_models = client.get("/api/v1/models", headers={"X-SDG-Role": "viewer"})
    assert res_models.status_code == 200
    assert all(m["status"] == "APPROVED" for m in res_models.json())

    res_reports = client.get("/api/v1/reports", headers={"X-SDG-Role": "viewer"})
    assert res_reports.status_code == 200
    assert all(r["status"] == "PUBLISHED" for r in res_reports.json())

    # Analyst cannot approve requests (no self-approval)
    res_decide = client.post(
        "/api/v1/approvals/APR-DEMO-21/decide",
        headers={"X-SDG-Role": "analyst"},
        json={"decision": "APPROVED", "rationale": "Attempt by analyst"},
    )
    assert res_decide.status_code == 403


def test_human_approval_gate_checklist_and_model_promotion_audit(client: TestClient):
    # Cannot approve when mandatory checklist is incomplete
    incomplete = client.post(
        "/api/v1/approvals/APR-DEMO-20/decide",
        headers={"X-SDG-Role": "principal"},
        json={"decision": "APPROVED", "rationale": "Force attempt"},
    )
    assert incomplete.status_code == 422

    # Principal Researcher approves APR-DEMO-21 (complete checklist) -> promotes MDL-EXP-04
    approved = client.post(
        "/api/v1/approvals/APR-DEMO-21/decide",
        headers={"X-SDG-Role": "principal"},
        json={"decision": "APPROVED", "rationale": "Calibration and bounds verified."},
    )
    assert approved.status_code == 200
    assert approved.json()["status"] == "APPROVED"

    models = client.get("/api/v1/models", headers={"X-SDG-Role": "principal"}).json()
    promoted = next(m for m in models if m["id"] == "MDL-EXP-04")
    assert promoted["status"] == "APPROVED"
    assert promoted["aamEligible"] is True

    audit = client.get("/api/v1/audit", headers={"X-SDG-Role": "principal"}).json()
    assert any(ev["actionType"] == "MODEL_APPROVED_FOR_AAM" for ev in audit)


def test_aam_governance_rejects_unapproved_and_out_of_bounds_weights(client: TestClient):
    # Experimental model MDL-EXP-04 must be rejected by AAM before approval
    bad_model = client.post(
        "/api/v1/aam/recompute",
        headers={"X-SDG-Role": "analyst"},
        json={
            "horizon": "30d",
            "requestedWeights": {"MDL-EXP-04": 0.5, "MDL-HYB-02": 0.5},
        },
    )
    assert bad_model.status_code == 400

    # Weight above max_bound (0.60 for MDL-HYB-02) must be rejected
    bad_bound = client.post(
        "/api/v1/aam/recompute",
        headers={"X-SDG-Role": "principal"},
        json={
            "horizon": "30d",
            "requestedWeights": {"MDL-HYB-02": 0.75, "MDL-ECM-01": 0.15, "MDL-ML-03": 0.10},
        },
    )
    assert bad_bound.status_code == 422

    # Valid bounded recomputation with simulated high disagreement triggers fallback & audit
    fallback_run = client.post(
        "/api/v1/aam/recompute",
        headers={"X-SDG-Role": "principal"},
        json={
            "horizon": "90d",
            "requestedWeights": {"MDL-HYB-02": 0.45, "MDL-ECM-01": 0.35, "MDL-ML-03": 0.20},
            "simulateHighDisagreement": True,
        },
    )
    assert fallback_run.status_code == 200
    dec = fallback_run.json()
    assert dec["fallbackTriggered"] is True
    assert dec["disagreementLevel"] == "high"

    verify = client.get(
        f"/api/v1/audit/verify/{dec['manifestHash']}",
        headers={"X-SDG-Role": "analyst"},
    )
    assert verify.status_code == 200
    assert verify.json()["integrityVerified"] is True


def test_isolated_experiment_submission_does_not_auto_approve(client: TestClient):
    created = client.post(
        "/api/v1/experiments",
        headers={"X-SDG-Role": "analyst"},
        json={
            "name": "VARX-Test-Run",
            "family": "Econometric",
            "targetHorizon": "30d",
        },
    )
    assert created.status_code == 201
    exp_id = created.json()["id"]

    submitted = client.post(
        f"/api/v1/experiments/{exp_id}/submit",
        headers={"X-SDG-Role": "analyst"},
    )
    assert submitted.status_code == 200
    assert submitted.json()["status"] == "PENDING"
