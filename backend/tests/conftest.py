"""Pytest fixtures providing an isolated test database and FastAPI TestClient."""

from __future__ import annotations

from pathlib import Path
import sys

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.core.security import hash_password
from backend.app.database.connection import Base
from backend.app.database.models import User
from backend.app.database.session import get_db
from backend.app.main import app


@pytest.fixture(scope="session")
def test_db_engine(tmp_path_factory):
    db_file = tmp_path_factory.mktemp("db") / "test_smartlead.db"
    engine = create_engine(f"sqlite:///{db_file.as_posix()}", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    yield engine
    engine.dispose()


@pytest.fixture()
def db_session(test_db_engine):
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_db_engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def client(test_db_engine):
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_db_engine)

    def _override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db

    # Ensure demo admin & sales accounts exist in isolated test DB
    db = TestingSessionLocal()
    try:
        if not db.query(User).filter(User.email == "admin@test.demo").first():
            db.add(
                User(
                    full_name="Test Admin",
                    email="admin@test.demo",
                    hashed_password=hash_password("TestAdmin#2026"),
                    role="admin",
                    is_active=True,
                )
            )
            db.add(
                User(
                    full_name="Test Sales",
                    email="sales@test.demo",
                    hashed_password=hash_password("TestSales#2026"),
                    role="sales_rep",
                    is_active=True,
                )
            )
            db.commit()
    finally:
        db.close()

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture()
def admin_headers(client):
    res = client.post("/api/v1/auth/login", json={"email": "admin@test.demo", "password": "TestAdmin#2026"})
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


@pytest.fixture()
def sales_headers(client):
    res = client.post("/api/v1/auth/login", json={"email": "sales@test.demo", "password": "TestSales#2026"})
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['access_token']}"}
