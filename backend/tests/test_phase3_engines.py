from fastapi.testclient import TestClient


def test_vintage_diff_and_snapshot_creation(client: TestClient):
    diff = client.get(
        "/api/v1/data/vintages/diff",
        params={"vintageA": "VINTAGE-DEMO-2026-12-01", "vintageB": "VINTAGE-DEMO-2026-12-08"},
    )
    assert diff.status_code == 200
    body = diff.json()
    assert body["observedDeltaPct"] == 3.5
    assert body["revisedCountDelta"] == 2

    snap = client.post(
        "/api/v1/data/vintages",
        headers={"X-SDG-Role": "analyst"},
        json={"notesAr": "لقطة بحثية جديدة (DEMO)", "notesEn": "New research snapshot (DEMO)"},
    )
    assert snap.status_code == 201
    assert snap.json()["vintageId"].startswith("VINTAGE-DEMO-")


def test_regime_recompute_and_rolling_backtest(client: TestClient):
    regime = client.post("/api/v1/regimes/recompute", headers={"X-SDG-Role": "analyst"})
    assert regime.status_code == 200
    r_data = regime.json()
    assert r_data["dominantRegime"] in ("calm", "pressure", "shock")
    assert abs((r_data["calmProb"] + r_data["pressureProb"] + r_data["shockProb"]) - 1.0) <= 0.02

    exp_short = client.post(
        "/api/v1/experiments",
        headers={"X-SDG-Role": "analyst"},
        json={"name": "Backtest-7d", "family": "Machine Learning", "targetHorizon": "7d"},
    )
    exp_long = client.post(
        "/api/v1/experiments",
        headers={"X-SDG-Role": "analyst"},
        json={"name": "Backtest-90d", "family": "Econometric", "targetHorizon": "90d"},
    )
    assert exp_short.status_code == 201
    assert exp_long.status_code == 201
    assert exp_short.json()["demoErrorMetric"] != exp_long.json()["demoErrorMetric"]


def test_governed_forecast_run_and_exploratory_maturity(client: TestClient):
    readiness = client.get("/api/v1/data/readiness")
    assert readiness.status_code == 200
    assert readiness.json()["canRunForecast"] is True

    run_30 = client.post(
        "/api/v1/predictions/run",
        headers={"X-SDG-Role": "analyst"},
        json={"horizon": "30d", "vintageId": "VINTAGE-DEMO-2026-12-08", "overrideShockPct": 10.0},
    )
    assert run_30.status_code == 200
    d30 = run_30.json()
    assert d30["isExploratory"] is False
    assert d30["thresholdMaturity"] == "validated"

    run_exp = client.post(
        "/api/v1/predictions/run",
        headers={"X-SDG-Role": "principal"},
        json={"horizon": "6-12m", "vintageId": "VINTAGE-DEMO-2026-12-08", "overrideShockPct": 0.0},
    )
    assert run_exp.status_code == 200
    d_exp = run_exp.json()
    assert d_exp["isExploratory"] is True
    assert d_exp["thresholdMaturity"] == "experimental"

    verify = client.get(
        f"/api/v1/audit/verify/{d_exp['manifestHash']}",
        headers={"X-SDG-Role": "analyst"},
    )
    assert verify.status_code == 200
    assert verify.json()["actionType"] == "FORECAST_RUN_EXECUTED"


def test_report_draft_approval_publication_and_manifest_export(client: TestClient):
    draft = client.post(
        "/api/v1/reports",
        headers={"X-SDG-Role": "analyst"},
        json={
            "titleAr": "تقرير بحثي تجريبي",
            "titleEn": "Phase 3 Verification Report (DEMO)",
            "type": "regime_brief",
            "vintageId": "VINTAGE-DEMO-2026-12-08",
        },
    )
    assert draft.status_code == 201
    rep_id = draft.json()["id"]
    assert draft.json()["status"] == "DRAFT"

    submitted = client.post(f"/api/v1/reports/{rep_id}/submit", headers={"X-SDG-Role": "analyst"})
    assert submitted.status_code == 200
    apr_id = submitted.json()["id"]

    # Analyst cannot publish
    forbidden = client.post(
        f"/api/v1/approvals/{apr_id}/decide",
        headers={"X-SDG-Role": "analyst"},
        json={"decision": "APPROVED", "rationale": "Unauthorized attempt"},
    )
    assert forbidden.status_code == 403

    # Principal Researcher approves -> report transitions to PUBLISHED
    approved = client.post(
        f"/api/v1/approvals/{apr_id}/decide",
        headers={"X-SDG-Role": "principal"},
        json={"decision": "APPROVED", "rationale": "Manifest and epistemic tags verified."},
    )
    assert approved.status_code == 200

    viewer_reports = client.get("/api/v1/reports", headers={"X-SDG-Role": "viewer"}).json()
    assert any(r["id"] == rep_id and r["status"] == "PUBLISHED" for r in viewer_reports)

    manifest = client.get(f"/api/v1/reports/{rep_id}/manifest")
    assert manifest.status_code == 200
    assert manifest.json()["reproducibilityManifest"]["isDemo"] is True
    assert len(manifest.json()["reproducibilityManifest"]["approvedModelPool"]) >= 3
