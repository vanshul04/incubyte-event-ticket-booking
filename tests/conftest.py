import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

os.environ["EVENTRA_TESTING"] = "1"

from backend.app import schemas, services
from backend.app.database import Base, get_db
from backend.app.main import app


@pytest.fixture()
def db_session_factory(tmp_path):
    db_file = tmp_path / "test_eventra.db"
    engine = create_engine(
        f"sqlite:///{db_file}",
        connect_args={"check_same_thread": False},
    )

    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL;")
        cursor.execute("PRAGMA foreign_keys=ON;")
        cursor.execute("PRAGMA busy_timeout=5000;")
        cursor.close()

    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    # Seed admin, organizer, and customer users
    db = TestingSessionLocal()
    services.create_user(
        db,
        schemas.UserCreate(email="admin@eventra.com", password="adminpassword", name="Admin"),
        role_override="ADMIN",
    )
    services.create_user(
        db,
        schemas.UserCreate(email="org@eventra.com", password="orgpassword", name="Organizer"),
        role_override="ORGANIZER",
    )
    services.create_user(
        db,
        schemas.UserCreate(email="user1@eventra.com", password="password123", name="User One"),
        role_override="CUSTOMER",
    )
    services.create_user(
        db,
        schemas.UserCreate(email="user2@eventra.com", password="password123", name="User Two"),
        role_override="CUSTOMER",
    )
    db.close()

    yield TestingSessionLocal
    engine.dispose()


@pytest.fixture()
def client(db_session_factory):
    def override_get_db():
        db = db_session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def get_auth_headers(client: TestClient, email: str, password: str) -> dict:
    res = client.post("/api/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.text
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
