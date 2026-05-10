from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.db.base import get_db
from app.models.user import User
from app.services.auth_service import AuthService
from app.core.exceptions import UnauthorizedException, ForbiddenException

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Extract and validate the current user from the JWT bearer token."""
    return AuthService.get_current_user(db, token)


def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """Ensure the current user's account is active."""
    if not current_user.is_active:
        raise UnauthorizedException("Account is deactivated")
    return current_user


def get_current_superuser(
    current_user: User = Depends(get_current_active_user),
) -> User:
    """Ensure the current user is a superuser / admin."""
    if not current_user.is_superuser:
        raise ForbiddenException("Admin privileges required")
    return current_user
