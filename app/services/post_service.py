from typing import Optional, List, Tuple
from datetime import datetime
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_, desc, asc
from app.models.post import Post
from app.models.user import User
from app.schemas.post import PostCreate, PostUpdate
from app.core.exceptions import NotFoundException, ForbiddenException


class PostService:
    @staticmethod
    def _base_query(db: Session):
        """Base query with author eagerly loaded."""
        return db.query(Post).options(
            joinedload(Post.author),
            joinedload(Post.reactions),
            joinedload(Post.comments),
        ).filter(Post.is_active == True)

    @staticmethod
    def get_by_id(db: Session, post_id: int) -> Post:
        post = PostService._base_query(db).filter(Post.id == post_id).first()
        if not post:
            raise NotFoundException(f"Post with id {post_id} not found")
        return post

    @staticmethod
    def create(db: Session, post_in: PostCreate, author: User) -> Post:
        post = Post(
            title=post_in.title,
            content=post_in.content,
            author_id=author.id,
        )
        db.add(post)
        db.commit()
        db.refresh(post)
        # Re-fetch with eager loads for the response
        return PostService.get_by_id(db, post.id)

    @staticmethod
    def update(db: Session, post_id: int, post_in: PostUpdate, current_user: User) -> Post:
        post = PostService.get_by_id(db, post_id)
        if post.author_id != current_user.id and not current_user.is_superuser:
            raise ForbiddenException("You can only edit your own posts")

        if post_in.title is not None:
            post.title = post_in.title
        if post_in.content is not None:
            post.content = post_in.content

        db.commit()
        db.refresh(post)
        return PostService.get_by_id(db, post.id)

    @staticmethod
    def delete(db: Session, post_id: int, current_user: User) -> None:
        post = PostService.get_by_id(db, post_id)
        if post.author_id != current_user.id and not current_user.is_superuser:
            raise ForbiddenException("You can only delete your own posts")

        post.is_active = False  # Soft delete
        db.commit()

    @staticmethod
    def hard_delete(db: Session, post_id: int, current_user: User) -> None:
        post = PostService.get_by_id(db, post_id)
        if not current_user.is_superuser:
            raise ForbiddenException("Only admins can permanently delete posts")

        db.delete(post)
        db.commit()

    @staticmethod
    def list_posts(
        db: Session,
        page: int = 1,
        size: int = 20,
        search: Optional[str] = None,
        author_id: Optional[int] = None,
        sort_by: str = "newest",
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None,
    ) -> Tuple[List[Post], int]:
        query = PostService._base_query(db)

        if search:
            search_term = f"%{search}%"
            query = query.filter(
                or_(Post.title.ilike(search_term), Post.content.ilike(search_term))
            )
        if author_id:
            query = query.filter(Post.author_id == author_id)
        if date_from:
            query = query.filter(Post.created_at >= date_from)
        if date_to:
            query = query.filter(Post.created_at <= date_to)

        # Sort options
        sort_map = {
            "newest": desc(Post.created_at),
            "oldest": asc(Post.created_at),
            "title": asc(Post.title),
        }
        order = sort_map.get(sort_by, desc(Post.created_at))
        query = query.order_by(order)

        total = query.count()
        posts = query.offset((page - 1) * size).limit(size).all()
        return posts, total

    @staticmethod
    def get_posts_by_author(db: Session, author_id: int, page: int = 1, size: int = 20) -> Tuple[List[Post], int]:
        return PostService.list_posts(db, page=page, size=size, author_id=author_id)
