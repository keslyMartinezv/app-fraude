from __future__ import annotations
from typing import Optional, List, Any
from pydantic import BaseModel


class ModelMetrics(BaseModel):
    precision: Optional[float] = None
    recall: Optional[float] = None
    accuracy: Optional[float] = None
    f1_score: Optional[float] = None
    false_positive_rate: Optional[float] = None


class DashboardSummary(BaseModel):
    total_transactions: int
    approved: int
    suspicious: int
    fraudulent: int
    risk_percentage: float
    model_metrics: Optional[ModelMetrics] = None


class DashboardTrends(BaseModel):
    labels: List[str]
    approved: List[int]
    suspicious: List[int]
    fraudulent: List[int]
