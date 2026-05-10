from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.auth import LoginRequest
from app.schemas.user import UserCreate
from app.core.security import verify_password, create_access_token, create_refresh_token, decode_token
from app.core.exceptions import UnauthorizedException, BadRequestException
from app.services.user_service import UserService


class AuthService:
    @staticmethod
    def register(db: Session, user_in: UserCreate) -> User:
        """Register a new user."""
        return UserService.create(db, user_in)

    @staticmethod
    def login(db: Session, login_in: LoginRequest) -> dict:
        """Authenticate user and return access + refresh tokens."""
        user = UserService.get_by_username(db, login_in.username)
        if not user:
            raise UnauthorizedException("Invalid username or password")

        if not verify_password(login_in.password, user.hashed_password):
            raise UnauthorizedException("Invalid username or password")

        if not user.is_active:
            raise UnauthorizedException("Account is deactivated")

        access_token = create_access_token(data={"sub": str(user.id)})
        refresh_token = create_refresh_token(data={"sub": str(user.id)})

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
        }

    @staticmethod
    def refresh_token(db: Session, refresh_token: str) -> dict:
        """Issue new access token from a valid refresh token."""
        payload = decode_token(refresh_token)
        if not payload or payload.get("type") != "refresh":
            raise UnauthorizedException("Invalid or expired refresh token")

        user_id = payload.get("sub")
        if not user_id:
            raise UnauthorizedException("Invalid token payload")

        user = UserService.get_by_id(db, int(user_id))
        if not user.is_active:
            raise UnauthorizedException("Account is deactivated")

        new_access_token = create_access_token(data={"sub": str(user.id)})
        new_refresh_token = create_refresh_token(data={"sub": str(user.id)})

        return {
            "access_token": new_access_token,
            "refresh_token": new_refresh_token,
            "token_type": "bearer",
        }

    @staticmethod
    def get_current_user(db: Session, token: str) -> User:
        """Decode token and return the current authenticated user."""
        payload = decode_token(token)
        if not payload or payload.get("type") != "access":
            raise UnauthorizedException("Invalid or expired access token")

        user_id = payload.get("sub")
        if not user_id:
            raise UnauthorizedException("Invalid token payload")

        user = UserService.get_by_id(db, int(user_id))
        if not user.is_active:
            raise UnauthorizedException("Account is deactivated")

        return user
