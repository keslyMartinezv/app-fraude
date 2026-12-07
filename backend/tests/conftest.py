import os
import tempfile

# Use SQLite for tests
os.environ["DATABASE_URL"] = "sqlite:///./test_app.db"
os.environ["MODEL_DIR"] = os.path.join(tempfile.gettempdir(), "ml_artifacts_test")
print("CONFTTEST MODEL_DIR =", os.environ.get("MODEL_DIR"), flush=True)
os.environ.setdefault("MODEL_ARTIFACT_DIR", os.path.join(tempfile.gettempdir(), "ml_artifacts_test"))
os.environ.setdefault("JWT_SECRET_KEY", "test-secret")

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.core.database import Base, engine, SessionLocal


@pytest.fixture(scope="session", autouse=True)
def setup_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture
def admin_token(client):
    resp = client.post("/api/v1/auth/login", json={"username": "admin", "password": "admin123"})
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


@pytest.fixture
def auth_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}