import base64
import hashlib
import hmac
import json
import secrets
import time
from typing import Any

from fastapi import HTTPException, status

from app.core.config import settings


def hash_password(password: str, salt: str | None = None) -> str:
    """Hash password with PBKDF2-HMAC-SHA256 and per-user random salt (pure stdlib)."""
    resolved_salt = salt or secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        resolved_salt.encode("utf-8"),
        100_000,
    )
    return f"pbkdf2_sha256$100000${resolved_salt}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        algo, iters_str, salt, expected_hex = stored_hash.split("$", 3)
        if algo != "pbkdf2_sha256":
            return False
        dk = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            int(iters_str),
        )
        return hmac.compare_digest(dk.hex(), expected_hex)
    except ValueError:
        return False


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


_VALID_ROLES = {"principal", "analyst", "viewer"}


def create_access_token(*, subject: str, role: str, full_name: str) -> str:
    """Create a real HMAC-SHA256 signed JWT (HS256) with strict header & claims."""
    if not subject or not subject.strip():
        raise ValueError("Token subject must not be empty.")
    if role not in _VALID_ROLES:
        raise ValueError("Invalid role for token issuance.")

    now = int(time.time())
    header = {"alg": settings.jwt_algorithm, "typ": "JWT"}
    payload = {
        "sub": subject.strip(),
        "role": role,
        "name": full_name,
        "iss": settings.jwt_issuer,
        "aud": settings.jwt_audience,
        "iat": now,
        "nbf": now,
        "exp": now + (settings.jwt_expire_minutes * 60),
        "jti": secrets.token_hex(12),
    }
    header_b64 = _b64url_encode(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    payload_b64 = _b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
    sig = hmac.new(
        settings.jwt_secret_key.encode("utf-8"),
        signing_input,
        hashlib.sha256,
    ).digest()
    return f"{header_b64}.{payload_b64}.{_b64url_encode(sig)}"


def decode_access_token(token: str) -> dict[str, Any]:
    """Verify fixed HS256 JWT header, signature, issuer, audience, claims, and lifetime."""
    try:
        if not token or not isinstance(token, str):
            raise ValueError("Missing token")
        parts = token.split(".")
        if len(parts) != 3:
            raise ValueError("Malformed JWT")
        header_b64, payload_b64, sig_b64 = parts

        header = json.loads(_b64url_decode(header_b64).decode("utf-8"))
        if not isinstance(header, dict):
            raise ValueError("Invalid header")
        if header.get("alg") != settings.jwt_algorithm or header.get("alg") != "HS256":
            raise ValueError("Unsupported JWT algorithm")
        if header.get("typ") != "JWT":
            raise ValueError("Invalid JWT type")
        if "crit" in header:
            raise ValueError("Unsupported critical header parameter")

        signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
        expected_sig = hmac.new(
            settings.jwt_secret_key.encode("utf-8"),
            signing_input,
            hashlib.sha256,
        ).digest()
        provided_sig = _b64url_decode(sig_b64)
        if not hmac.compare_digest(expected_sig, provided_sig):
            raise ValueError("Invalid signature")

        payload = json.loads(_b64url_decode(payload_b64).decode("utf-8"))
        if not isinstance(payload, dict):
            raise ValueError("Invalid payload")
        if payload.get("iss") != settings.jwt_issuer:
            raise ValueError("Invalid token issuer")
        if payload.get("aud") != settings.jwt_audience:
            raise ValueError("Invalid token audience")

        sub = payload.get("sub")
        if not isinstance(sub, str) or not sub.strip():
            raise ValueError("Invalid subject")

        now = int(time.time())
        exp = payload.get("exp")
        if not isinstance(exp, (int, float)) or int(exp) <= now:
            raise ValueError("Token expired")

        nbf = payload.get("nbf")
        if nbf is not None and (not isinstance(nbf, (int, float)) or int(nbf) > now):
            raise ValueError("Token not yet valid")

        iat = payload.get("iat")
        if iat is not None and not isinstance(iat, (int, float)):
            raise ValueError("Invalid issued-at claim")

        role = payload.get("role")
        if not isinstance(role, str) or role not in _VALID_ROLES:
            raise ValueError("Invalid role claim")

        return payload
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
