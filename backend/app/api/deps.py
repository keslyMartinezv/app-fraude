from __future__ import annotations
from sqlalchemy.orm import Session
from fastapi import Depends

from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models.user import User
from app.services.auth_service import AuthService
from app.services.user_service import UserService
from app.services.transaction_service import TransactionService
from app.services.fraud_service import FraudService
from app.services.alert_service import AlertService
from app.services.dashboard_service import DashboardService
from app.services.ml_service import MLService
from app.services.audit_service import AuditService


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(db)


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    return UserService(db)


def get_transaction_service(db: Session = Depends(get_db)) -> TransactionService:
    return TransactionService(db)


def get_fraud_service(db: Session = Depends(get_db)) -> FraudService:
    return FraudService(db)


def get_alert_service(db: Session = Depends(get_db)) -> AlertService:
    return AlertService(db)


def get_dashboard_service(db: Session = Depends(get_db)) -> DashboardService:
    return DashboardService(db)


def get_ml_service(db: Session = Depends(get_db)) -> MLService:
    return MLService(db)


def get_audit_service(db: Session = Depends(get_db)) -> AuditService:
    return AuditService(db)
