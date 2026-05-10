from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from app.models.user import UserRole, User
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import hash_password
from app.core.exceptions import ConflictException, NotFoundException


class UserService:
    @staticmethod
    def get_by_id(db: Session, user_id: int) -> User:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundException(f"User with id {user_id} not found.")
        return user

    @staticmethod
    def get_by_username(db: Session, username: str) -> Optional[User]:
        return db.query(User).filter(User.username == username).first()

    @staticmethod
    def get_by_email(db: Session, email: str) -> Optional[User]:
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def create(db: Session, user_in: UserCreate) -> User:
        if UserService.get_by_username(db, user_in.username):
            raise ConflictException(f"Username '{user_in.username}' is already taken")
        if UserService.get_by_email(db, user_in.email):
            raise ConflictException(f"Email '{user_in.email}' is already registered")

        user = User(
            username=user_in.username,
            email=user_in.email,
            full_name=user_in.full_name,
            hashed_password=hash_password(user_in.password),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def update(db: Session, user: User, user_in: UserUpdate) -> User:
        if user_in.email and user_in.email != user.email:
            existing = UserService.get_by_email(db, user_in.email)
            if existing:
                raise ConflictException("Email already in use")
            user.email = user_in.email

        if user_in.full_name is not None:
            user.full_name = user_in.full_name
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def list_users(db: Session, page: int = 1, size: int = 20) -> Tuple[List[User], int]:
        query = db.query(User)
        total = query.count()
        users = query.offset((page - 1) * size).limit(size).all()
        return users, total

    @staticmethod
    def deactivate(db: Session, user: User) -> User:
        user.is_active = False
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def activate(db: Session, user: User) -> User:
        user.is_active = True
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def set_role(db: Session, user: User, role: UserRole) -> User:
        user.role = role
        db.commit()
        db.refresh(user)
        return user
