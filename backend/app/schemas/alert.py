from __future__ import annotations
import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class AlertUpdate(BaseModel):
    status: Optional[str] = None
    assigned_to: Optional[uuid.UUID] = None
    notes: Optional[str] = None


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
