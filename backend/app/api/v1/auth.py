from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.governance import RoleType, record_audit_event, require_roles, utc_now_str
from app.core.security import create_access_token, decode_access_token, hash_password, verify_password
from app.models.entities import ResearchUserORM

router = APIRouter(prefix="/auth", tags=["Authentication & Session RBAC"])


class LoginPayload(BaseModel):
    email: str = Field(..., min_length=3, max_length=160)
    password: str = Field(..., min_length=4, max_length=128)


class UserCreatePayload(BaseModel):
    email: str = Field(..., min_length=3, max_length=160)
    fullName: str = Field(..., min_length=2, max_length=160)
    role: RoleType
    password: str = Field(..., min_length=8, max_length=128)


@router.post("/login")
def login(payload: LoginPayload, db: Session = Depends(get_db)):
    user = (
        db.query(ResearchUserORM)
        .filter(ResearchUserORM.email == payload.email.strip().lower())
        .first()
    )
    if user is None or not user.is_active or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid research account credentials.",
        )

    token = create_access_token(subject=user.email, role=user.role, full_name=user.full_name)
    record_audit_event(
        db,
        actor=user.full_name,
        actor_role=user.role,  # type: ignore[arg-type]
        action_type="RESEARCHER_SESSION_AUTHENTICATED",
        target_artifact=user.email,
        vintage_id="SYSTEM",
        payload={"method": "HS256_JWT"},
    )
    db.commit()

    return {
        "accessToken": token,
        "tokenType": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "fullName": user.full_name,
            "role": user.role,
        },
    }


@router.get("/me")
def get_current_session(
    authorization: str | None = Header(default=None, alias="Authorization"),
):
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Bearer token.",
        )
    claims = decode_access_token(authorization.split(" ", 1)[1].strip())
    return {
        "email": claims.get("sub"),
        "role": claims.get("role"),
        "fullName": claims.get("name"),
        "exp": claims.get("exp"),
    }


@router.post("/users", status_code=status.HTTP_201_CREATED)
def create_research_user(
    payload: UserCreatePayload,
    db: Session = Depends(get_db),
    _role: RoleType = Depends(require_roles("principal")),
):
    normalized_email = payload.email.strip().lower()
    if db.query(ResearchUserORM).filter(ResearchUserORM.email == normalized_email).first():
        raise HTTPException(status_code=409, detail="User with this email already exists.")

    new_user = ResearchUserORM(
        id=f"USR-{normalized_email.split('@')[0].upper()[:12]}",
        email=normalized_email,
        full_name=payload.fullName,
        role=payload.role,
        password_hash=hash_password(payload.password),
        is_active=True,
        created_at=utc_now_str(),
    )
    db.add(new_user)
    record_audit_event(
        db,
        actor="Principal Researcher",
        actor_role="principal",
        action_type="RESEARCH_USER_PROVISIONED",
        target_artifact=normalized_email,
        vintage_id="SYSTEM",
        payload={"role": payload.role},
    )
    db.commit()
    return {
        "id": new_user.id,
        "email": new_user.email,
        "fullName": new_user.full_name,
        "role": new_user.role,
    }
