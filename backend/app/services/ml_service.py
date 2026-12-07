from __future__ import annotations
import uuid
from datetime import datetime, timezone
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.model_version import ModelVersion
from app.models.model_training import ModelTraining
from app.repositories.model_repo import ModelRepository
from app.ml.inference import ensure_model, predict, reset_cache, train_model as ml_train
from app.services.audit_service import AuditService


class MLService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = ModelRepository(db)

    def list_models(self) -> list[ModelVersion]:
        return self.repo.list_versions()

    def active_model(self) -> ModelVersion | None:
        return self.repo.get_active()

    def train(self, dataset_size: int = 5000, algorithm: str = "random_forest") -> ModelTraining:
        # create training record
        training = ModelTraining(
            dataset_name="synthetic",
            dataset_size=dataset_size,
            training_status="running",
            started_at=datetime.now(timezone.utc),
        )
        training = self.repo.create_training(training)

        try:
            result = ml_train(dataset_size=dataset_size, algorithm=algorithm)
            metrics = result["metrics"]
            # create model version
            mv = ModelVersion(
                model_name=result["model_name"],
                version=result["version"],
                algorithm=result["algorithm"],
                precision=metrics["precision"],
                recall=metrics["recall"],
                accuracy=metrics["accuracy"],
                f1_score=metrics["f1_score"],
                false_positive_rate=metrics["false_positive_rate"],
                training_date=datetime.now(timezone.utc),
                model_path=result["model_path"],
                is_active=True,
            )
            mv = self.repo.create_version(mv)
            training.model_version_id = mv.id
            training.training_status = "completed"
            training.metrics = metrics
            training.completed_at = datetime.now(timezone.utc)
            training = self.repo.update_training(training)
            reset_cache()
            try:
                AuditService(self.db).log(action="model.trained", entity_type="model_version", entity_id=mv.id, details={"algorithm": result["algorithm"], "version": result["version"]})
            except Exception:
                pass
            return training
        except Exception as e:
            training.training_status = "failed"
            training.metrics = {"error": str(e)}
            training.completed_at = datetime.now(timezone.utc)
            self.repo.update_training(training)
            raise

    def list_trainings(self) -> list[ModelTraining]:
        return self.repo.list_trainings()

    def metrics(self) -> dict:
        active = self.repo.get_active()
        cached = ensure_model()
        art = cached["artifact"]
        if not active:
            mv = ModelVersion(
                model_name=art["model_name"],
                version=art["version"],
                algorithm=art["algorithm"],
                precision=art["metrics"]["precision"],
                recall=art["metrics"]["recall"],
                accuracy=art["metrics"]["accuracy"],
                f1_score=art["metrics"]["f1_score"],
                false_positive_rate=art["metrics"]["false_positive_rate"],
                training_date=datetime.now(timezone.utc),
                model_path=cached["path"],
                is_active=True,
            )
            active = self.repo.create_version(mv)
        m = active
        cm = art["metrics"].get("confusion_matrix")
        if art["version"] != m.version:
            # try find artifact matching active version? fallback cached
            pass
        return {
            "precision": float(m.precision) if m.precision is not None else 0.0,
            "recall": float(m.recall) if m.recall is not None else 0.0,
            "accuracy": float(m.accuracy) if m.accuracy is not None else 0.0,
            "f1_score": float(m.f1_score) if m.f1_score is not None else 0.0,
            "false_positive_rate": float(m.false_positive_rate) if m.false_positive_rate is not None else 0.0,
            "confusion_matrix": cm,
        }

    def predict(self, features: dict) -> dict:
        return predict(features)
