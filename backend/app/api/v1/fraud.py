from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException
from uuid import UUID
from app.api.deps import get_fraud_service
from app.core.security import get_current_user
from app.schemas.fraud import AnalyzeRequest, FraudAnalysisResponse
from app.services.fraud_service import FraudService

router = APIRouter()


@router.post("/analyze", response_model=FraudAnalysisResponse)
def analyze(payload: AnalyzeRequest, svc: FraudService = Depends(get_fraud_service),
           current_user=Depends(get_current_user)):
    try:
        analysis = svc.analyze_transaction(payload.transaction_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return analysis


@router.get("/analysis/{analysis_id}", response_model=FraudAnalysisResponse)
def get_analysis(analysis_id: UUID, svc: FraudService = Depends(get_fraud_service),
                 current_user=Depends(get_current_user)):
    analysis = svc.get_analysis(analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return analysis
