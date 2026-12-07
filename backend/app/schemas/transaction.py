from __future__ import annotations
import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel, ConfigDict, Field


class TransactionCreate(BaseModel):
    external_transaction_id: str
    customer_id: str
    amount: Decimal
    currency: str = "USD"
    transaction_type: str
    transaction_date: datetime
    location: Optional[str] = None
    country: Optional[str] = None
    device_id: Optional[str] = None


class TransactionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    external_transaction_id: str
    customer_id: str
    amount: Decimal
    currency: str
    transaction_type: str
    transaction_date: datetime
    location: Optional[str] = None
    country: Optional[str] = None
    device_id: Optional[str] = None
    status: str
    created_at: datetime


class FraudAnalysisRead(BaseModel):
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


class AlertRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    transaction_id: uuid.UUID
    fraud_analysis_id: Optional[uuid.UUID] = None
    severity: str
    description: Optional[str] = None
    status: str
    assigned_to: Optional[uuid.UUID] = None
    created_at: datetime


class TransactionDetail(TransactionRead):
    fraud_analyses: List[FraudAnalysisRead] = []
    alerts: List[AlertRead] = []
