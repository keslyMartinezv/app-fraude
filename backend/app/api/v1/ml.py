from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException
from app.api.deps import get_ml_service
from app.core.security import get_current_user
from app.schemas.ml import ModelVersionRead, ModelTrainingRead, TrainRequest, PredictRequest, PredictResponse, MLMetrics
from app.services.ml_service import MLService

router = APIRouter()


@router.get("/models", response_model=list[ModelVersionRead])
def list_models(svc: MLService = Depends(get_ml_service), current_user=Depends(get_current_user)):
    return svc.list_models()


@router.get("/models/active", response_model=ModelVersionRead)
def active_model(svc: MLService = Depends(get_ml_service), current_user=Depends(get_current_user)):
    m = svc.active_model()
    if not m:
        raise HTTPException(status_code=404, detail="No active model")
    return m


@router.post("/train", response_model=ModelTrainingRead)
def train(payload: TrainRequest, svc: MLService = Depends(get_ml_service),
          current_user=Depends(get_current_user)):
    try:
        return svc.train(dataset_size=payload.dataset_size or 5000, algorithm=payload.algorithm or "random_forest")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/trainings", response_model=list[ModelTrainingRead])
def list_trainings(svc: MLService = Depends(get_ml_service), current_user=Depends(get_current_user)):
    return svc.list_trainings()


@router.get("/metrics", response_model=MLMetrics)
def metrics(svc: MLService = Depends(get_ml_service), current_user=Depends(get_current_user)):
    return svc.metrics()


@router.post("/predict", response_model=PredictResponse)
def predict(payload: PredictRequest, svc: MLService = Depends(get_ml_service),
            current_user=Depends(get_current_user)):
    return svc.predict(payload.features)
