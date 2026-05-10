from fastapi import APIRouter, Depends, Query
from typing import Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.db.base import get_db
from app.models.user import User
from app.schemas.post import PostCreate, PostUpdate, PostResponse, PostListResponse
from app.schemas.common import PaginatedResponse, MessageResponse
from app.services.post_service import PostService
from app.core.dependencies import get_current_active_user

router = APIRouter(prefix="/api/posts", tags=["Posts"])


@router.get("/", response_model=PaginatedResponse[PostListResponse])
def list_posts(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    author_id: Optional[int] = None,
    sort_by: str = Query("newest", pattern="^(newest|oldest|title)$"),
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    db: Session = Depends(get_db),
):
    """List posts with search, filtering, and pagination."""
    posts, total = PostService.list_posts(
        db,
        page=page,
        size=size,
        search=search,
        author_id=author_id,
        sort_by=sort_by,
        date_from=date_from,
        date_to=date_to,
    )
    return {
        "items": posts,
        "total": total,
        "page": page,
        "size": size,
        "pages": (total + size - 1) // size,
    }


@router.get("/{post_id}", response_model=PostResponse)
def get_post(post_id: int, db: Session = Depends(get_db)):
    """Get a single post by ID."""
    return PostService.get_by_id(db, post_id)


@router.post("/", response_model=PostResponse, status_code=201)
def create_post(
    post_in: PostCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Create a new post (authenticated)."""
    return PostService.create(db, post_in, current_user)


@router.put("/{post_id}", response_model=PostResponse)
def update_post(
    post_id: int,
    post_in: PostUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Update a post (owner or admin)."""
    return PostService.update(db, post_id, post_in, current_user)


@router.delete("/{post_id}", response_model=MessageResponse)
def delete_post(
    post_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """Soft-delete a post (owner or admin)."""
    PostService.delete(db, post_id, current_user)
    return {"message": "Post deleted successfully"}


@router.get("/author/{author_id}", response_model=PaginatedResponse[PostListResponse])
def get_posts_by_author(
    author_id: int,
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Get all posts by a specific author."""
    posts, total = PostService.get_posts_by_author(db, author_id, page=page, size=size)
    return {
        "items": posts,
        "total": total,
        "page": page,
        "size": size,
        "pages": (total + size - 1) // size,
    }
