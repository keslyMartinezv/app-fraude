from __future__ import annotations
import uuid
from sqlalchemy.orm import Session
from app.core.security import get_password_hash
from app.models.user import User
from app.repositories.user_repo import UserRepository
from app.schemas.user import UserUpdate


class UserService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = UserRepository(db)

    def get(self, user_id) -> User | None:
        return self.repo.get_by_id(user_id)

    def list(self, skip=0, limit=100) -> list[User]:
        return self.repo.list(skip, limit)

    def update(self, user_id, data: UserUpdate) -> User:
        user = self.repo.get_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        if data.username is not None:
            user.username = data.username
        if data.email is not None:
            user.email = data.email
        if data.role is not None:
            user.role = data.role
        if data.is_active is not None:
            user.is_active = data.is_active
        if data.password is not None:
            user.password_hash = get_password_hash(data.password)
        return self.repo.update(user)

    def delete(self, user_id) -> None:
        user = self.repo.get_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        self.repo.delete(user)
