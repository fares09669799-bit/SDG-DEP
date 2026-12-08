from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import settings
from app.core.database import Base, get_db
from app.main import app
from app.services.seed import seed_demo_data


@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    orig_env = settings.app_env
    orig_auth = settings.auth_required
    orig_fallback = settings.allow_header_role_fallback
    orig_seed = settings.allow_demo_seed
    orig_create = settings.auto_create_tables

    settings.app_env = "test"
    settings.auth_required = False
    settings.allow_header_role_fallback = True
    settings.allow_demo_seed = False
    settings.auto_create_tables = False

    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        future=True,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)
    Base.metadata.create_all(bind=engine)

    db: Session = TestingSessionLocal()
    seed_demo_data(db, dev_password="SDG-DeP-Dev!2026")
    db.close()

    def override_get_db() -> Generator[Session, None, None]:
        session = TestingSessionLocal()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        settings.app_env = orig_env
        settings.auth_required = orig_auth
        settings.allow_header_role_fallback = orig_fallback
        settings.allow_demo_seed = orig_seed
        settings.auto_create_tables = orig_create
