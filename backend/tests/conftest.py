import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import main
from app.db.base import Base
from app.db.session import get_db


@pytest.fixture
def client(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_session = sessionmaker(
        autocommit=False, autoflush=False, bind=engine
    )

    def override_get_db():
        with testing_session() as db:
            yield db

    # Requests and application startup must use the same disposable database.
    monkeypatch.setattr(main, "engine", engine)
    monkeypatch.setattr(main.settings, "seed_demo_data", False)
    monkeypatch.setitem(main.app.dependency_overrides, get_db, override_get_db)

    try:
        with TestClient(main.app) as test_client:
            yield test_client
    finally:
        Base.metadata.drop_all(bind=engine)
        engine.dispose()
