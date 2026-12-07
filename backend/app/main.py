from __future__ import annotations
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import init_db, SessionLocal, Base
from app.core.security import get_password_hash
from app.models.user import User
from app.repositories.user_repo import UserRepository
from app.api.v1.router import api_router
from app.ml.inference import ensure_model


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    # seed admin if none
    db = SessionLocal()
    try:
        repo = UserRepository(db)
        if repo.count() == 0:
            admin = User(
                username="admin",
                email="admin@example.com",
                password_hash=get_password_hash("admin123"),
                role="admin",
            )
            repo.create(admin)
            analyst = User(
                username="analyst",
                email="analyst@example.com",
                password_hash=get_password_hash("analyst123"),
                role="analyst",
            )
            repo.create(analyst)
            viewer = User(
                username="viewer",
                email="viewer@example.com",
                password_hash=get_password_hash("viewer123"),
                role="viewer",
            )
            repo.create(viewer)
    finally:
        db.close()
    # ensure model artifact exists (train if missing)
    try:
        cached = ensure_model()
        art = cached["artifact"] if "artifact" in cached else cached
        db2 = SessionLocal()
        try:
            from app.repositories.model_repo import ModelRepository
            from app.models.model_version import ModelVersion
            repo = ModelRepository(db2)
            if repo.get_active() is None:
                mv = ModelVersion(
                    model_name=art.get("model_name", "fraud_detection"),
                    version=art.get("version", "1.0.0"),
                    algorithm=art.get("algorithm", "random_forest"),
                    precision=art["metrics"]["precision"],
                    recall=art["metrics"]["recall"],
                    accuracy=art["metrics"]["accuracy"],
                    f1_score=art["metrics"]["f1_score"],
                    false_positive_rate=art["metrics"]["false_positive_rate"],
                    training_date=datetime.now(timezone.utc),
                    model_path=cached.get("path", ""),
                    is_active=True,
                )
                repo.create_version(mv)
        finally:
            db2.close()
    except Exception:
        pass
    yield


app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/v1/health")
def health_v1():
    return {"status": "ok"}
