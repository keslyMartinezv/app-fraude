from __future__ import annotations
import uuid
from datetime import datetime
from typing import Optional, Any, List
from pydantic import BaseModel, ConfigDict


class ModelVersionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    model_name: str
    version: str
    algorithm: str
    precision: Optional[float] = None
    recall: Optional[float] = None
    accuracy: Optional[float] = None
    f1_score: Optional[float] = None
    false_positive_rate: Optional[float] = None
    training_date: Optional[datetime] = None
    model_path: Optional[str] = None
    is_active: bool


class ModelTrainingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    model_version_id: Optional[uuid.UUID] = None
    dataset_name: Optional[str] = None
    dataset_size: Optional[int] = None
    training_status: str
    metrics: Optional[dict] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class TrainRequest(BaseModel):
    dataset_size: Optional[int] = 5000
    algorithm: Optional[str] = "random_forest"


class PredictRequest(BaseModel):
    features: dict


class PredictResponse(BaseModel):
    prediction: str
    risk_score: float
    risk_level: str
    factors: List[Any] = []


class MLMetrics(BaseModel):
    precision: float
    recall: float
    accuracy: float
    f1_score: float
    false_positive_rate: float
    confusion_matrix: Any
