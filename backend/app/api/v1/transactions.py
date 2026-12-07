from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Query
from uuid import UUID
from app.api.deps import get_transaction_service
from app.core.security import get_current_user
from app.schemas.transaction import TransactionCreate, TransactionRead, TransactionDetail, FraudAnalysisRead, AlertRead
from app.schemas.common import Page
from app.services.transaction_service import TransactionService

router = APIRouter()


@router.post("", response_model=TransactionRead, status_code=201)
def create_transaction(payload: TransactionCreate,
                      svc: TransactionService = Depends(get_transaction_service),
                      current_user=Depends(get_current_user)):
    tx = svc.create(payload)
    return tx


@router.get("", response_model=Page[TransactionRead])
def list_transactions(page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100),
                      status: str | None = None, risk_level: str | None = None,
                      search: str | None = None,
                      svc: TransactionService = Depends(get_transaction_service),
                      current_user=Depends(get_current_user)):
    result = svc.list(page, size, status, risk_level, search)
    return {
        "items": result["items"],
        "total": result["total"],
        "page": result["page"],
        "size": result["size"],
    }


@router.get("/{transaction_id}", response_model=TransactionDetail)
def get_transaction(transaction_id: UUID,
                    svc: TransactionService = Depends(get_transaction_service),
                    current_user=Depends(get_current_user)):
    res = svc.detail(transaction_id)
    if not res:
        raise HTTPException(status_code=404, detail="Transaction not found")
    tx, analyses, alerts = res
    data = TransactionRead.model_validate(tx).model_dump()
    data["fraud_analyses"] = [FraudAnalysisRead.model_validate(a) for a in analyses]
    data["alerts"] = [AlertRead.model_validate(a) for a in alerts]
    return data


@router.get("/{transaction_id}/history", response_model=list[FraudAnalysisRead])
def transaction_history(transaction_id: UUID,
                        svc: TransactionService = Depends(get_transaction_service),
                        current_user=Depends(get_current_user)):
    return svc.history(transaction_id)
