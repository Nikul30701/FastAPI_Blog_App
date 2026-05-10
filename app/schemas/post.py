from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import datetime
from app.schemas.user import UserListResponse


class PostBase(BaseModel):
    title: str
    content: str

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 3:
            raise ValueError("Title must be at least 3 characters long")
        if len(v) > 255:
            raise ValueError("Title must be at most 255 characters long")
        return v

    @field_validator("content")
    @classmethod
    def validate_content(cls, v: str) -> str:
        if len(v.strip()) < 10:
            raise ValueError("Content must be at least 10 characters long")
        return v


class PostCreate(PostBase):
    pass


class PostUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None


class PostResponse(PostBase):
    id: int
    author_id: int
    author: UserListResponse
    is_active: bool
    like_count: int = 0
    dislike_count: int = 0
    total_reactions: int = 0
    comment_count: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PostListResponse(BaseModel):
    """Lightweight post for list views (no full content)."""
    id: int
    title: str
    author_id: int
    author: UserListResponse
    is_active: bool
    like_count: int = 0
    dislike_count: int = 0
    comment_count: int = 0
    created_at: datetime

    model_config = {"from_attributes": True}
