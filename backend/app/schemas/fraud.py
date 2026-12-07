from __future__ import annotations
import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class AnalyzeRequest(BaseModel):
    transaction_id: uuid.UUID


class FraudAnalysisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    transaction_id: uuid.UUID
    model_version: str
    risk_score: float
    risk_level: str
    prediction: str
    analysis_details: Optional[dict] = None
    processing_time_ms: Optional[int] = None
    created_at: datetime
