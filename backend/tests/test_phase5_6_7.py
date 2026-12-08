from fastapi.testclient import TestClient


def test_phase5_economic_analytics_backtest_and_isolated_sandbox(client: TestClient):
    econ = client.get("/api/v1/economics/analytics")
    assert econ.status_code == 200
    eb = econ.json()
    assert eb["latestSpreadPct"] > 0
    assert eb["officialParallelCorrelation"] > 0
    assert len(eb["confirmedEvents"]) >= 2

    bt = client.get("/api/v1/predictions/30d/backtest")
    assert bt.status_code == 200
    assert bt.json()["rmse"] >= 0
    assert len(bt.json()["points"]) >= 4

    before_prod = client.get("/api/v1/predictions/30d").json()["summaries"]
    before_30d = next(s["demoMedianRate"] for s in before_prod if s["horizon"] == "30d")

    sbx = client.post(
        "/api/v1/predictions/sandbox",
        headers={"X-SDG-Role": "analyst"},
        json={"horizon": "30d", "shockPct": 25.0, "templateId": "SHOCK_CORRIDOR_25"},
    )
    assert sbx.status_code == 200
    assert sbx.json()["isolated"] is True
    assert sbx.json()["nonProduction"] is True
    assert sbx.json()["stressedMedian"] > sbx.json()["baselineMedian"]

    # Confirm production summary was NOT mutated by sandbox
    after_prod = client.get("/api/v1/predictions/30d").json()["summaries"]
    after_30d = next(s["demoMedianRate"] for s in after_prod if s["horizon"] == "30d")
    assert after_30d == before_30d


def test_phase6_threshold_governance_and_supabase_status(client: TestClient):
    supa = client.get("/api/v1/system/supabase-status", headers={"X-SDG-Role": "principal"})
    assert supa.status_code == 200
    assert supa.json()["projectRef"] == "ridgevvxlgtequajttjx"
    assert "ml" in supa.json()["alignedSchemas"]

    proposed = client.post(
        "/api/v1/warnings/thresholds",
        headers={"X-SDG-Role": "analyst"},
        json={
            "horizon": "90d",
            "thresholdPct": 18.0,
            "notesEn": "Proposed 90d tail risk threshold for review.",
        },
    )
    assert proposed.status_code == 201
    thresh_id = proposed.json()["thresholdId"]
    apr_id = proposed.json()["approvalRequestId"]
    assert proposed.json()["maturity"] == "experimental"

    # Principal Researcher validates via authenticated JWT in Approval Center
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "principal@sdg-dep.local", "password": "SDG-DeP-Dev!2026"},
    )
    principal_token = login_res.json()["accessToken"]
    approved = client.post(
        f"/api/v1/approvals/{apr_id}/decide",
        headers={"Authorization": f"Bearer {principal_token}"},
        json={"decision": "APPROVED", "rationale": "Backtested false-alarm rate acceptable."},
    )
    assert approved.status_code == 200

    thresholds = client.get("/api/v1/warnings/thresholds").json()
    target = next(t for t in thresholds if t["id"] == thresh_id)
    assert target["maturity"] == "validated"
    assert target["approvedBy"] == "Principal Researcher"


def test_phase7_markdown_and_latex_report_exports(client: TestClient):
    md = client.get("/api/v1/reports/RPT-DEMO-2026-12/export", params={"format": "markdown"})
    assert md.status_code == 200
    assert md.json()["filename"] == "RPT-DEMO-2026-12.md"
    assert "Reproducibility Manifest Hash" in md.json()["content"]

    tex = client.get("/api/v1/reports/RPT-DEMO-2026-12/export", params={"format": "latex"})
    assert tex.status_code == 200
    assert tex.json()["filename"] == "RPT-DEMO-2026-12.tex"
    assert "@techreport{sdgdep_RPT-DEMO-2026-12" in tex.json()["content"]

    bad = client.get("/api/v1/reports/RPT-DEMO-2026-12/export", params={"format": "docx"})
    assert bad.status_code == 400
