from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, status
from uuid import UUID
from app.api.deps import get_user_service
from app.core.security import get_current_user, require_role
from app.schemas.user import UserRead, UserUpdate
from app.services.user_service import UserService

router = APIRouter()


@router.get("", response_model=list[UserRead])
def list_users(skip: int = 0, limit: int = 100,
              svc: UserService = Depends(get_user_service),
              current_user=Depends(require_role("admin"))):
    return svc.list(skip, limit)


@router.get("/{user_id}", response_model=UserRead)
def get_user(user_id: UUID, svc: UserService = Depends(get_user_service),
             current_user=Depends(get_current_user)):
    user = svc.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.put("/{user_id}", response_model=UserRead)
def update_user(user_id: UUID, payload: UserUpdate,
                svc: UserService = Depends(get_user_service),
                current_user=Depends(get_current_user)):
    try:
        user = svc.update(user_id, payload)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: UUID, svc: UserService = Depends(get_user_service),
                current_user=Depends(require_role("admin"))):
    try:
        svc.delete(user_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
