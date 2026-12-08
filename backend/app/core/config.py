import secrets
from pydantic_settings import BaseSettings, SettingsConfigDict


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
    demo_mode: bool = True

    # Phase 4 Cryptographic Auth Settings
    auth_required: bool = False
    jwt_secret_key: str = secrets.token_hex(32)
    jwt_expire_minutes: int = 480

    # Optional Supabase Project Alignment (Publishable client info only)
    supabase_url: str = ""
    supabase_publishable_key: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
