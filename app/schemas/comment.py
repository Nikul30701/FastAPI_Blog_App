from pydantic import BaseModel, field_validator
from typing import Optional, List
from datetime import datetime
from app.schemas.user import UserListResponse


class CommentBase(BaseModel):
    content: str

    @field_validator("content")
    @classmethod
    def validate_content(cls, v: str) -> str:
        if len(v.strip()) < 1:
            raise ValueError("Content must be at least 1 character long")
        if len(v.strip()) > 2000:
            raise ValueError("Content must be at most 2000 characters long")
        return v


class CommentCreate(CommentBase):
    parent_id: Optional[int] = None


class CommentUpdate(BaseModel):
    content: Optional[str] = None


class CommentResponse(CommentBase):
    id: int
    post_id: int
    author_id: int
    parent_id: Optional[int] = None
    author: UserListResponse
    replies: List["CommentResponse"] = []
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# Rebuild for self-referential forward ref
CommentResponse.model_rebuild()
