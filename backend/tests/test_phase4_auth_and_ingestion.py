from fastapi.testclient import TestClient

from app.core.config import settings


def test_cryptographic_jwt_login_and_auth_required_enforcement(client: TestClient):
    # Invalid password rejected
    bad = client.post(
        "/api/v1/auth/login",
        json={"email": "principal@sdg-dep.local", "password": "wrong-password"},
    )
    assert bad.status_code == 401

    # Valid login issues HS256 JWT
    ok_principal = client.post(
        "/api/v1/auth/login",
        json={"email": "principal@sdg-dep.local", "password": "SDG-DeP-Dev!2026"},
    )
    assert ok_principal.status_code == 200
    principal_token = ok_principal.json()["accessToken"]
    assert ok_principal.json()["user"]["role"] == "principal"

    ok_analyst = client.post(
        "/api/v1/auth/login",
        json={"email": "analyst@sdg-dep.local", "password": "SDG-DeP-Dev!2026"},
    )
    analyst_token = ok_analyst.json()["accessToken"]

    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {principal_token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "principal@sdg-dep.local"

    # Tampered signature rejected
    tampered = principal_token[:-4] + "ABCD"
    bad_me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {tampered}"})
    assert bad_me.status_code == 401

    # Enforce AUTH_REQUIRED=True
    original = settings.auth_required
    settings.auth_required = True
    try:
        no_auth = client.get("/api/v1/dashboard/overview")
        assert no_auth.status_code == 401

        # Analyst JWT cannot approve
        analyst_try = client.post(
            "/api/v1/approvals/APR-DEMO-21/decide",
            headers={"Authorization": f"Bearer {analyst_token}"},
            json={"decision": "APPROVED", "rationale": "Analyst attempt via JWT"},
        )
        assert analyst_try.status_code == 403

        # Principal JWT succeeds
        principal_try = client.post(
            "/api/v1/approvals/APR-DEMO-21/decide",
            headers={"Authorization": f"Bearer {principal_token}"},
            json={"decision": "APPROVED", "rationale": "Verified via HS256 JWT."},
        )
        assert principal_try.status_code == 200
    finally:
        settings.auth_required = original


def test_csv_ingestion_detects_revisions_and_seals_vintage(client: TestClient):
    csv_payload = (
        "date,officialRate,parallelRate,epistemic,eventNote\n"
        "2026-12,110.2,146.0,observed,Revised Dec rate from CBOS\n"
        "2026-12-09,110.5,147.1,observed,New observation\n"
    )
    res = client.post(
        "/api/v1/data/ingest",
        headers={"X-SDG-Role": "analyst"},
        json={
            "sourceCode": "CBOS",
            "defaultEpistemic": "observed",
            "csvText": csv_payload,
        },
    )
    assert res.status_code == 201
    body = res.json()
    assert body["insertedCount"] == 1
    assert body["revisedCount"] == 1
    assert body["vintageId"].startswith("VINTAGE-INGEST-")

    bundle = client.get("/api/v1/data/bundle").json()
    dec_row = next(o for o in bundle["observations"] if o["date"] == "2026-12")
    assert dec_row["epistemic"] == "revised"
    assert dec_row["parallelRate"] == 146.0

    audit = client.get("/api/v1/audit", headers={"X-SDG-Role": "analyst"}).json()
    assert any(ev["actionType"] == "DATASET_BATCH_INGESTED" for ev in audit)
