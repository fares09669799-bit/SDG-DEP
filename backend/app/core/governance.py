import hashlib
import json
from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import decode_access_token
from app.models.entities import AuditEventORM

RoleType = Literal["principal", "analyst", "viewer"]


def utc_now_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def compute_manifest_hash(payload: dict[str, object]) -> str:
    """Create a deterministic SHA-256 reproducibility digest for governance records."""
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str)
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return f"sha256:{digest[:16]}"


def get_role_context(
    authorization: str | None = Header(default=None, alias="Authorization"),
    x_sdg_role: str | None = Header(default=None, alias="X-SDG-Role"),
) -> RoleType:
    """
    Phase 4 RBAC resolver:
    - If Authorization: Bearer <jwt> is supplied, cryptographically verifies HS256 JWT and reads its role claim.
    - If AUTH_REQUIRED=true and no valid Bearer token is present, rejects with 401 Unauthorized.
    - In local research mode (AUTH_REQUIRED=false), falls back to X-SDG-Role header (defaulting to principal for local dev compatibility).
    """
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization.split(" ", 1)[1].strip()
        claims = decode_access_token(token)
        role_claim = str(claims.get("role", "")).strip().lower()
        if role_claim not in ("principal", "analyst", "viewer"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="JWT token contains an invalid governance role claim.",
            )
        return role_claim  # type: ignore[return-value]

    if settings.auth_required:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required: supply Authorization Bearer JWT.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    normalized = (x_sdg_role or "principal").strip().lower()
    if normalized not in ("principal", "analyst", "viewer"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid X-SDG-Role. Must be principal, analyst, or viewer.",
        )
    return normalized  # type: ignore[return-value]


def require_roles(*allowed: RoleType):
    def _checker(validated: RoleType = Depends(get_role_context)) -> RoleType:
        if validated not in allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    f"Governance RBAC restriction: role '{validated}' is not authorized. "
                    f"Required: {', '.join(allowed)}."
                ),
            )
        return validated

    return _checker


def record_audit_event(
    db: Session,
    *,
    actor: str,
    actor_role: RoleType,
    action_type: str,
    target_artifact: str,
    vintage_id: str,
    payload: dict[str, object],
    manifest_hash: str | None = None,
) -> AuditEventORM:
    """Append an immutable audit record with a deterministic reproducibility manifest hash."""
    resolved_hash = manifest_hash or compute_manifest_hash(
        {
            "actor": actor,
            "actor_role": actor_role,
            "action_type": action_type,
            "target_artifact": target_artifact,
            "vintage_id": vintage_id,
            "payload": payload,
        }
    )
    event = AuditEventORM(
        id=f"AUD-{uuid4().hex[:8].upper()}",
        timestamp=utc_now_str(),
        actor=actor,
        actor_role=actor_role,
        action_type=action_type,
        target_artifact=target_artifact,
        vintage_id=vintage_id,
        manifest_hash=resolved_hash,
        integrity_verified=True,
        payload_json=json.dumps(payload, ensure_ascii=False, default=str),
    )
    db.add(event)
    return event
