from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.base import get_db
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate, UserListResponse
from app.schemas.common import PaginatedResponse
from app.services.user_service import UserService
from app.core.dependencies import get_current_active_user, get_current_superuser

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.get("/", response_model=PaginatedResponse[UserListResponse])
def list_users(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """List all users (public, lightweight view)."""
    users, total = UserService.list_users(db, page=page, size=size)
    return {
        "items": users,
        "total": total,
        "page": page,
        "size": size,
        "pages": (total + size - 1) // size,
    }


@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """Get a user by ID."""
    return UserService.get_by_id(db, user_id)


@router.put("/me", response_model=UserResponse)
def update_me(
    user_in: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Update the current user's profile."""
    return UserService.update(db, current_user, user_in)


@router.post("/{user_id}/deactivate", response_model=UserResponse)
def deactivate_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_superuser),
):
    """Deactivate a user account (admin only)."""
    user = UserService.get_by_id(db, user_id)
    return UserService.deactivate(db, user)


@router.post("/{user_id}/activate", response_model=UserResponse)
def activate_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_superuser),
):
    """Activate a user account (admin only)."""
    user = UserService.get_by_id(db, user_id)
    return UserService.activate(db, user)
