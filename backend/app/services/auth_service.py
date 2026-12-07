from __future__ import annotations
import uuid
from sqlalchemy.orm import Session
from app.core.security import get_password_hash, verify_password, create_access_token
from app.models.user import User
from app.repositories.user_repo import UserRepository
from app.schemas.user import UserCreate
from app.services.audit_service import AuditService


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = UserRepository(db)

    def register(self, data: UserCreate) -> User:
        if self.repo.get_by_username(data.username):
            raise ValueError("Username already exists")
        if self.repo.get_by_email(data.email):
            raise ValueError("Email already exists")
        user = User(
            username=data.username,
            email=data.email,
            password_hash=get_password_hash(data.password),
            role=data.role,
        )
        return self.repo.create(user)

    def authenticate(self, username: str, password: str) -> User | None:
        user = self.repo.get_by_username(username)
        if not user:
            return None
        if not verify_password(password, user.password_hash):
            return None
        return user

    def login(self, username: str, password: str) -> dict:
        user = self.authenticate(username, password)
        if not user:
            raise ValueError("Invalid credentials")
        token = create_access_token({"sub": str(user.id), "role": user.role})
        try:
            AuditService(self.db).log(user_id=user.id, action="user.login", entity_type="user", entity_id=user.id, details={"username": user.username})
        except Exception:
            pass
        return {"access_token": token, "token_type": "bearer", "user": user}
