from __future__ import annotations
import uuid
from sqlalchemy.orm import Session
from app.models.model_version import ModelVersion
from app.models.model_training import ModelTraining


class ModelRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_versions(self) -> list[ModelVersion]:
        return self.db.query(ModelVersion).order_by(ModelVersion.training_date.desc()).all()

    def get_active(self) -> ModelVersion | None:
        return self.db.query(ModelVersion).filter(ModelVersion.is_active == True).first()  # noqa: E712

    def get_by_id(self, mv_id) -> ModelVersion | None:
        return self.db.get(ModelVersion, uuid.UUID(str(mv_id)) if not isinstance(mv_id, uuid.UUID) else mv_id)

    def get_by_version(self, version: str) -> ModelVersion | None:
        return self.db.query(ModelVersion).filter(ModelVersion.version == version).first()

    def create_version(self, mv: ModelVersion) -> ModelVersion:
        # deactivate others if active
        if mv.is_active:
            self.db.query(ModelVersion).update({ModelVersion.is_active: False})
        self.db.add(mv)
        self.db.commit()
        self.db.refresh(mv)
        return mv

    def list_trainings(self) -> list[ModelTraining]:
        return self.db.query(ModelTraining).order_by(ModelTraining.started_at.desc()).all()

    def create_training(self, mt: ModelTraining) -> ModelTraining:
        self.db.add(mt)
        self.db.commit()
        self.db.refresh(mt)
        return mt

    def update_training(self, mt: ModelTraining) -> ModelTraining:
        self.db.commit()
        self.db.refresh(mt)
        return mt
