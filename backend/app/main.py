from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import is_production_like, settings, validate_runtime_security
from app.core.database import Base, SessionLocal, engine
from app.services.seed import seed_demo_data


@asynccontextmanager
async def lifespan(_app: FastAPI):
    validate_runtime_security(settings)
    env = settings.app_env.strip().lower()

    if not is_production_like(settings) and env != "test":
        if settings.auto_create_tables:
            Base.metadata.create_all(bind=engine)
        if settings.allow_demo_seed and settings.demo_mode:
            db = SessionLocal()
            try:
                seed_demo_data(db)
            finally:
                db.close()
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=settings.cors_allowed_headers,
)


@app.get("/health", tags=["System"])
def health_check():
    return {
        "status": "ok",
        "service": settings.app_name,
        "version": settings.app_version,
        "environment": settings.app_env,
        "demoMode": settings.demo_mode,
        "authRequired": settings.auth_required,
        "supabaseConfigured": bool(settings.supabase_url and settings.supabase_publishable_key),
        "databaseEngine": "postgresql" if "postgres" in settings.database_url else "sqlite",
    }


app.include_router(api_router, prefix=settings.api_v1_prefix)
