import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import is_production_like, settings
from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.entities import AuditEventORM, ResearchUserORM

RoleType = Literal["principal", "analyst", "viewer"]
_VALID_ROLES = ("principal", "analyst", "viewer")


@dataclass(frozen=True)
class ActorContext:
    """Resolved authenticated actor identity and authoritative DB role."""

    user_id: str | None
    email: str | None
    full_name: str
    role: RoleType
    auth_method: Literal["jwt", "dev_header", "dev_default"]


def utc_now_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def compute_manifest_hash(payload: dict[str, object]) -> str:
    """Create a deterministic SHA-256 reproducibility digest for governance records."""
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str)
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return f"sha256:{digest[:16]}"


def get_actor_context(
    db: Session = Depends(get_db),
    authorization: str | None = Header(default=None, alias="Authorization"),
    x_sdg_role: str | None = Header(default=None, alias="X-SDG-Role"),
) -> ActorContext:
    """
    BATCH 1 Hardened RBAC Resolver:
    1. If Authorization header is present, require valid HS256 Bearer JWT, look up
       ResearchUserORM in DB, verify is_active=True, and enforce authoritative DB role
       (ignoring JWT role claim and X-SDG-Role header completely).
    2. If no Authorization header is present:
       - Reject with 401 when auth_required=True, in staging/production, or when
         allow_header_role_fallback=False.
       - Otherwise (non-production local dev/test fallback only), resolve X-SDG-Role
         with least-privilege default 'viewer' (never 'principal').
    """
    if authorization is not None and authorization.strip():
        scheme_parts = authorization.strip().split(" ", 1)
        if len(scheme_parts) != 2 or scheme_parts[0].lower() != "bearer" or not scheme_parts[1].strip():
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Malformed Authorization header; Bearer token required.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        token = scheme_parts[1].strip()
        claims = decode_access_token(token)
        subject_email = str(claims.get("sub", "")).strip().lower()
        if not subject_email:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="JWT subject is missing.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        user = (
            db.query(ResearchUserORM)
            .filter(ResearchUserORM.email == subject_email)
            .first()
        )
        if user is None or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Account is missing or deactivated.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        db_role = str(user.role).strip().lower()
        if db_role not in _VALID_ROLES:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Account has an invalid governance role.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return ActorContext(
            user_id=user.id,
            email=user.email,
            full_name=user.full_name,
            role=db_role,  # type: ignore[arg-type]
            auth_method="jwt",
        )

    if settings.auth_required or is_production_like(settings) or not settings.allow_header_role_fallback:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required: supply Authorization Bearer JWT.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    raw_role = (x_sdg_role or "viewer").strip().lower()
    if raw_role not in _VALID_ROLES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid X-SDG-Role. Must be principal, analyst, or viewer.",
        )

    fallback_names = {
        "principal": "Dev Context (Principal)",
        "analyst": "Dev Context (Analyst)",
        "viewer": "Dev Context (Viewer)",
    }
    return ActorContext(
        user_id=None,
        email=None,
        full_name=fallback_names[raw_role],
        role=raw_role,  # type: ignore[arg-type]
        auth_method="dev_header" if x_sdg_role else "dev_default",
    )


def get_role_context(
    actor: ActorContext = Depends(get_actor_context),
) -> RoleType:
    """Backward-compatible dependency returning the resolved authoritative role."""
    return actor.role


def require_actor(*allowed: RoleType):
    def _checker(actor: ActorContext = Depends(get_actor_context)) -> ActorContext:
        if actor.role not in allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    f"Governance RBAC restriction: role '{actor.role}' is not authorized. "
                    f"Required: {', '.join(allowed)}."
                ),
            )
        return actor

    return _checker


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
