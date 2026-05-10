from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.base import get_db
from app.models.user import User
from app.schemas.comment import CommentCreate, CommentUpdate, CommentResponse
from app.schemas.common import PaginatedResponse, MessageResponse
from app.services.comment_service import CommentService
from app.core.dependencies import get_current_active_user

router = APIRouter(prefix="/api/posts/{post_id}/comments", tags=["Comments"])


@router.get("/", response_model=PaginatedResponse[CommentResponse])
def list_comments(
    post_id: int,
    page: int = Query(1, ge=1),
    size: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """List top-level comments for a post (replies are nested)."""
    comments, total = CommentService.list_by_post(db, post_id, page=page, size=size)
    return {
        "items": comments,
        "total": total,
        "page": page,
        "size": size,
        "pages": (total + size - 1) // size,
    }


@router.post("/", response_model=CommentResponse, status_code=201)
def create_comment(
    post_id: int,
    comment_in: CommentCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Add a comment to a post (optionally as a reply to another comment)."""
    return CommentService.create(db, post_id, comment_in, current_user)


@router.put("/{comment_id}", response_model=CommentResponse)
def update_comment(
    post_id: int,
    comment_id: int,
    comment_in: CommentUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Update a comment (owner or admin)."""
    return CommentService.update(db, comment_id, comment_in, current_user)


@router.delete("/{comment_id}", response_model=MessageResponse)
def delete_comment(
    post_id: int,
    comment_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Delete a comment (owner or admin)."""
    CommentService.delete(db, comment_id, current_user)
    return {"message": "Comment deleted successfully"}
