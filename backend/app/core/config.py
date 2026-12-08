import logging
import secrets

from pydantic import PrivateAttr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger("sdg_dep.config")

_NON_PROD_ENVS = {"development", "test"}
_WEAK_SECRET_VALUES = {
    "",
    "changeme",
    "secret",
    "dev-secret",
    "replace_with_32_byte_random_hex_before_production",
}


class Settings(BaseSettings):
    app_name: str = "SDG-DeP Research Intelligence API"
    app_version: str = "0.4.0"
    app_env: str = "development"
    api_v1_prefix: str = "/api/v1"
    database_url: str = "sqlite:///./sdg_dep_phase2.db"
    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ]
    cors_allowed_headers: list[str] = [
        "Authorization",
        "Content-Type",
        "X-SDG-Role",
    ]
    demo_mode: bool = True

    # BATCH 1 Security Containment & Startup Controls
    auth_required: bool = False
    allow_header_role_fallback: bool = True
    allow_demo_seed: bool = False
    auto_create_tables: bool = False

    # Cryptographic JWT Settings (fixed HS256 algorithm + issuer/audience validation)
    jwt_secret_key: str = ""
    jwt_algorithm: str = "HS256"
    jwt_issuer: str = "sdg-dep-api"
    jwt_audience: str = "sdg-dep-client"
    jwt_expire_minutes: int = 480

    # Optional Supabase Project Alignment (Publishable client info only)
    supabase_url: str = ""
    supabase_publishable_key: str = ""

    _ephemeral_jwt_secret: bool = PrivateAttr(default=False)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @model_validator(mode="after")
    def _initialize_and_validate(self) -> "Settings":
        env = self.app_env.strip().lower()
        if not self.jwt_secret_key.strip():
            if env in _NON_PROD_ENVS:
                # Ephemeral process-local key strictly for non-production development/test runs
                self.jwt_secret_key = secrets.token_hex(32)
                self._ephemeral_jwt_secret = True
                logger.warning(
                    "JWT_SECRET_KEY not configured; generated ephemeral key for %s runtime.",
                    env,
                )
            else:
                raise ValueError(
                    "JWT_SECRET_KEY must be explicitly configured outside development/test environments."
                )
        validate_runtime_security(self)
        return self


def is_production_like(cfg: Settings) -> bool:
    return cfg.app_env.strip().lower() not in _NON_PROD_ENVS


def validate_runtime_security(cfg: Settings) -> None:
    """Fail-fast security validation for staging/production and strict auth setups."""
    env = cfg.app_env.strip().lower()
    secret = cfg.jwt_secret_key.strip()

    if cfg.jwt_algorithm != "HS256":
        raise ValueError("Unsupported JWT algorithm configuration; HS256 is required.")

    if env not in _NON_PROD_ENVS:
        if not cfg.auth_required:
            raise ValueError(
                f"AUTH_REQUIRED must be true when APP_ENV={cfg.app_env!r}."
            )
        if cfg.allow_header_role_fallback:
            raise ValueError(
                f"ALLOW_HEADER_ROLE_FALLBACK must be false when APP_ENV={cfg.app_env!r}."
            )
        if cfg.allow_demo_seed or cfg.demo_mode:
            raise ValueError(
                f"DEMO_MODE and ALLOW_DEMO_SEED must be false when APP_ENV={cfg.app_env!r}."
            )
        if cfg.auto_create_tables:
            raise ValueError(
                f"AUTO_CREATE_TABLES must be false when APP_ENV={cfg.app_env!r}; use migrations."
            )
        if cfg._ephemeral_jwt_secret or len(secret) < 32 or _is_weak_secret(secret):
            raise ValueError(
                "A strong, explicit JWT_SECRET_KEY (>= 32 chars, non-placeholder) is required in non-dev environments."
            )
        if "*" in cfg.cors_origins:
            raise ValueError("Wildcard CORS origins are forbidden outside development/test.")
    elif cfg.auth_required and (len(secret) < 32 or _is_weak_secret(secret)):
        raise ValueError(
            "When AUTH_REQUIRED=true, JWT_SECRET_KEY must be at least 32 characters and non-placeholder."
        )


def _is_weak_secret(secret: str) -> bool:
    lowered = secret.lower()
    if lowered in _WEAK_SECRET_VALUES:
        return True
    return lowered.startswith("replace_with") or lowered.startswith("changeme")


settings = Settings()
