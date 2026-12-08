import hashlib
import hmac
import json
import time

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings, settings
from app.core.database import get_db
from app.core.security import _b64url_encode, create_access_token
from app.main import app
from app.models.entities import ResearchUserORM
from app.services.seed import seed_demo_data


def _login(client: TestClient, email: str, password: str = "SDG-DeP-Dev!2026") -> str:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    return res.json()["accessToken"]


def _forge_jwt(header: dict[str, object], payload: dict[str, object], secret: str) -> str:
    h_b64 = _b64url_encode(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    p_b64 = _b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{h_b64}.{p_b64}".encode("ascii")
    sig = hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).digest()
    return f"{h_b64}.{p_b64}.{_b64url_encode(sig)}"


def test_production_config_fail_fast_and_seed_refusal(client: TestClient):
    strong_secret = "a" * 64

    with pytest.raises(ValueError, match="AUTH_REQUIRED"):
        Settings(
            app_env="production",
            auth_required=False,
            allow_header_role_fallback=False,
            allow_demo_seed=False,
            demo_mode=False,
            auto_create_tables=False,
            jwt_secret_key=strong_secret,
        )

    with pytest.raises(ValueError, match="ALLOW_HEADER_ROLE_FALLBACK"):
        Settings(
            app_env="production",
            auth_required=True,
            allow_header_role_fallback=True,
            allow_demo_seed=False,
            demo_mode=False,
            auto_create_tables=False,
            jwt_secret_key=strong_secret,
        )

    with pytest.raises(ValueError, match="DEMO_MODE|ALLOW_DEMO_SEED"):
        Settings(
            app_env="production",
            auth_required=True,
            allow_header_role_fallback=False,
            allow_demo_seed=True,
            demo_mode=False,
            auto_create_tables=False,
            jwt_secret_key=strong_secret,
        )

    with pytest.raises(ValueError, match="JWT_SECRET_KEY"):
        Settings(
            app_env="production",
            auth_required=True,
            allow_header_role_fallback=False,
            allow_demo_seed=False,
            demo_mode=False,
            auto_create_tables=False,
            jwt_secret_key="replace_with_32_byte_random_hex_before_production",
        )

    valid_prod = Settings(
        app_env="production",
        auth_required=True,
        allow_header_role_fallback=False,
        allow_demo_seed=False,
        demo_mode=False,
        auto_create_tables=False,
        jwt_secret_key=strong_secret,
    )
    assert valid_prod.auth_required is True

    # Seed utility must refuse execution in production
    orig_env = settings.app_env
    settings.app_env = "production"
    try:
        db_gen = app.dependency_overrides[get_db]()
        db = next(db_gen)
        with pytest.raises(RuntimeError, match="forbidden"):
            seed_demo_data(db, dev_password="SDG-DeP-Dev!2026")
    finally:
        settings.app_env = orig_env


def test_default_fallback_is_least_privilege_viewer_and_blocks_restricted_routes(client: TestClient):
    # No Authorization and no X-SDG-Role must default to 'viewer', NEVER 'principal'
    assert client.get("/api/v1/approvals").status_code == 403
    assert client.get("/api/v1/audit").status_code == 403
    assert client.get("/api/v1/audit/verify/sha256:99ab12...d7f1").status_code == 403
    assert client.get("/api/v1/system/supabase-status").status_code == 403
    assert client.get("/api/v1/experiments").status_code == 403

    # Unpublished IN_REVIEW / DRAFT reports cannot be leaked via /manifest or /export
    assert client.get("/api/v1/reports/RPT-DEMO-EW-09/manifest").status_code == 403
    assert client.get("/api/v1/reports/RPT-DEMO-EW-09/export").status_code == 403

    # Published report remains readable to viewer
    assert client.get("/api/v1/reports/RPT-DEMO-2026-12/manifest").status_code == 200
    assert client.get("/api/v1/reports/RPT-DEMO-2026-12/export").status_code == 200

    # Dashboard hides audit activities and unpublished models from viewer
    dash = client.get("/api/v1/dashboard/overview")
    assert dash.status_code == 200
    assert dash.json()["activities"] == []
    assert all(m["status"] == "APPROVED" for m in dash.json()["models"])


def test_auth_required_enforces_401_across_all_protected_endpoints(client: TestClient):
    # Verify exact OpenAPI endpoint inventory count (38 total: 2 public + 36 protected)
    spec_paths = app.openapi()["paths"]
    all_ops = [(m.upper(), p) for p, ops in spec_paths.items() for m in ops]
    assert len(all_ops) == 38

    protected_ops = [
        (m, p) for (m, p) in all_ops if p not in ("/health", "/api/v1/auth/login")
    ]
    assert len(protected_ops) == 36

    sample_paths = {
        "/api/v1/predictions/{horizon}": "/api/v1/predictions/30d",
        "/api/v1/predictions/{horizon}/backtest": "/api/v1/predictions/30d/backtest",
        "/api/v1/audit/verify/{manifest_hash}": "/api/v1/audit/verify/sha256:99ab12...d7f1",
        "/api/v1/reports/{report_id}/manifest": "/api/v1/reports/RPT-DEMO-2026-12/manifest",
        "/api/v1/reports/{report_id}/export": "/api/v1/reports/RPT-DEMO-2026-12/export",
        "/api/v1/reports/{report_id}/submit": "/api/v1/reports/RPT-DEMO-EW-09/submit",
        "/api/v1/experiments/{exp_id}/submit": "/api/v1/experiments/EXP-DEMO-01/submit",
        "/api/v1/approvals/{request_id}/decide": "/api/v1/approvals/APR-DEMO-21/decide",
    }

    orig_auth = settings.auth_required
    settings.auth_required = True
    try:
        assert client.get("/health").status_code == 200

        for method, raw_path in protected_ops:
            path = sample_paths.get(raw_path, raw_path)
            params = (
                {"vintageA": "VINTAGE-DEMO-2026-12-01", "vintageB": "VINTAGE-DEMO-2026-12-08"}
                if raw_path == "/api/v1/data/vintages/diff"
                else None
            )
            # Even with spoofed X-SDG-Role: principal header, AUTH_REQUIRED must enforce 401
            resp = client.request(
                method,
                path,
                params=params,
                headers={"X-SDG-Role": "principal"},
                json={} if method == "POST" else None,
            )
            assert resp.status_code == 401, f"{method} {path} returned {resp.status_code}"
    finally:
        settings.auth_required = orig_auth


def test_role_matrix_approvals_audit_system_and_jwt_header_isolation(client: TestClient):
    viewer_jwt = _login(client, "viewer@sdg-dep.local")
    analyst_jwt = _login(client, "analyst@sdg-dep.local")
    principal_jwt = _login(client, "principal@sdg-dep.local")

    # Viewer JWT + spoofed X-SDG-Role: principal MUST stay strictly 'viewer'
    spoof_headers = {"Authorization": f"Bearer {viewer_jwt}", "X-SDG-Role": "principal"}
    assert client.get("/api/v1/approvals", headers=spoof_headers).status_code == 403
    assert client.get("/api/v1/audit", headers=spoof_headers).status_code == 403
    assert client.get("/api/v1/audit/verify/sha256:99ab12...d7f1", headers=spoof_headers).status_code == 403
    assert client.get("/api/v1/system/supabase-status", headers=spoof_headers).status_code == 403
    assert client.get("/api/v1/reports/RPT-DEMO-EW-09/manifest", headers=spoof_headers).status_code == 403
    assert client.get("/api/v1/reports/RPT-DEMO-EW-09/export", headers=spoof_headers).status_code == 403

    # Analyst allowed on /approvals, /audit, /audit/verify, and unpublished /reports/{id}/manifest; blocked on /system/supabase-status
    analyst_headers = {"Authorization": f"Bearer {analyst_jwt}"}
    assert client.get("/api/v1/approvals", headers=analyst_headers).status_code == 200
    audit_res = client.get("/api/v1/audit", headers=analyst_headers)
    assert audit_res.status_code == 200
    first_hash = audit_res.json()[0]["manifestHash"]
    assert client.get(f"/api/v1/audit/verify/{first_hash}", headers=analyst_headers).status_code == 200
    assert client.get("/api/v1/reports/RPT-DEMO-EW-09/manifest", headers=analyst_headers).status_code == 200
    assert client.get("/api/v1/system/supabase-status", headers=analyst_headers).status_code == 403

    # Principal allowed on /system/supabase-status
    assert client.get(
        "/api/v1/system/supabase-status",
        headers={"Authorization": f"Bearer {principal_jwt}"},
    ).status_code == 200


def test_jwt_db_user_state_immediate_revocation_and_role_downgrade(client: TestClient):
    analyst_jwt = _login(client, "analyst@sdg-dep.local")
    assert client.get("/api/v1/audit", headers={"Authorization": f"Bearer {analyst_jwt}"}).status_code == 200

    # Downgrade user's role in DB without changing the already-issued JWT -> immediate 403!
    db_gen = app.dependency_overrides[get_db]()
    db = next(db_gen)
    user = db.query(ResearchUserORM).filter(ResearchUserORM.email == "analyst@sdg-dep.local").first()
    assert user is not None
    user.role = "viewer"
    db.commit()

    assert client.get("/api/v1/audit", headers={"Authorization": f"Bearer {analyst_jwt}"}).status_code == 403
    me_res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {analyst_jwt}"})
    assert me_res.status_code == 200
    assert me_res.json()["role"] == "viewer"

    # Deactivate user in DB -> immediate 401 across protected endpoints & /auth/me!
    user.is_active = False
    db.commit()
    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {analyst_jwt}"}).status_code == 401
    assert client.get("/api/v1/dashboard/overview", headers={"Authorization": f"Bearer {analyst_jwt}"}).status_code == 401


def test_jwt_header_algorithm_and_claims_validation(client: TestClient):
    now = int(time.time())
    base_claims = {
        "sub": "principal@sdg-dep.local",
        "role": "principal",
        "name": "Principal Researcher",
        "iss": settings.jwt_issuer,
        "aud": settings.jwt_audience,
        "iat": now,
        "nbf": now,
        "exp": now + 3600,
    }

    # alg=none rejection
    alg_none = _forge_jwt({"alg": "none", "typ": "JWT"}, base_claims, settings.jwt_secret_key)
    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {alg_none}"}).status_code == 401

    # Wrong issuer rejection
    wrong_iss = _forge_jwt(
        {"alg": "HS256", "typ": "JWT"},
        {**base_claims, "iss": "evil-issuer"},
        settings.jwt_secret_key,
    )
    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {wrong_iss}"}).status_code == 401

    # Wrong audience rejection
    wrong_aud = _forge_jwt(
        {"alg": "HS256", "typ": "JWT"},
        {**base_claims, "aud": "other-client"},
        settings.jwt_secret_key,
    )
    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {wrong_aud}"}).status_code == 401

    # Expired token rejection
    expired = _forge_jwt(
        {"alg": "HS256", "typ": "JWT"},
        {**base_claims, "exp": now - 5},
        settings.jwt_secret_key,
    )
    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {expired}"}).status_code == 401

    # Malformed Authorization header never falls back to X-SDG-Role
    assert (
        client.get(
            "/api/v1/approvals",
            headers={"Authorization": "Basic dXNlcjpwYXNz", "X-SDG-Role": "principal"},
        ).status_code
        == 401
    )


def test_unique_user_id_generation_and_real_actor_audit_logging(client: TestClient):
    principal_jwt = _login(client, "principal@sdg-dep.local")
    p_headers = {"Authorization": f"Bearer {principal_jwt}"}

    # Two users sharing the same email prefix across different domains must NOT collide
    u1 = client.post(
        "/api/v1/auth/users",
        headers=p_headers,
        json={
            "email": "nadia@cbos.gov.sd",
            "fullName": "Dr. Nadia Hassan",
            "role": "principal",
            "password": "StrongPassword!2026",
        },
    )
    u2 = client.post(
        "/api/v1/auth/users",
        headers=p_headers,
        json={
            "email": "nadia@uofk.edu.sd",
            "fullName": "Nadia Researcher",
            "role": "analyst",
            "password": "StrongPassword!2026",
        },
    )
    assert u1.status_code == 201
    assert u2.status_code == 201
    assert u1.json()["id"] != u2.json()["id"]

    # Authenticate as Dr. Nadia Hassan and approve a governance request -> audit log must record real identity!
    nadia_jwt = _login(client, "nadia@cbos.gov.sd", "StrongPassword!2026")
    dec = client.post(
        "/api/v1/approvals/APR-DEMO-21/decide",
        headers={"Authorization": f"Bearer {nadia_jwt}"},
        json={"decision": "APPROVED", "rationale": "Audited real actor identity."},
    )
    assert dec.status_code == 200
    assert dec.json()["reviewedBy"] == "Dr. Nadia Hassan"

    audit = client.get("/api/v1/audit", headers={"Authorization": f"Bearer {nadia_jwt}"}).json()
    match = next(ev for ev in audit if ev["actionType"] == "MODEL_APPROVED_FOR_AAM")
    assert match["actor"] == "Dr. Nadia Hassan"

    # Real HS256 token sanity check
    valid_custom = create_access_token(
        subject="nadia@uofk.edu.sd", role="analyst", full_name="Nadia Researcher"
    )
    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {valid_custom}"})
    assert me.status_code == 200
    assert me.json()["fullName"] == "Nadia Researcher"
