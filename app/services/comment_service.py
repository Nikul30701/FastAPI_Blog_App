from typing import List, Tuple, Optional
from sqlalchemy.orm import Session, joinedload
from app.models.comment import Comment
from app.models.post import Post
from app.models.user import User
from app.schemas.comment import CommentCreate, CommentUpdate
from app.core.exceptions import NotFoundException, ForbiddenException


class CommentService:
    @staticmethod
    def _base_query(db: Session):
        return db.query(Comment).options(
            joinedload(Comment.author),
            joinedload(Comment.replies).joinedload(Comment.author),
        )

    @staticmethod
    def get_by_id(db: Session, comment_id: int) -> Comment:
        comment = CommentService._base_query(db).filter(Comment.id == comment_id).first()
        if not comment:
            raise NotFoundException(f"Comment with id {comment_id} not found")
        return comment

    @staticmethod
    def create(db: Session, post_id: int, comment_in: CommentCreate, author: User) -> Comment:
        # Verify the post exists
        post = db.query(Post).filter(Post.id == post_id, Post.is_active == True).first()
        if not post:
            raise NotFoundException(f"Post with id {post_id} not found")

        # If it's a reply, verify the parent comment exists and belongs to the same post
        if comment_in.parent_id:
            parent = db.query(Comment).filter(
                Comment.id == comment_in.parent_id,
                Comment.post_id == post_id,
            ).first()
            if not parent:
                raise NotFoundException("Parent comment not found on this post")

        comment = Comment(
            content=comment_in.content,
            post_id=post_id,
            author_id=author.id,
            parent_id=comment_in.parent_id,
        )
        db.add(comment)
        db.commit()
        db.refresh(comment)
        return CommentService.get_by_id(db, comment.id)

    @staticmethod
    def update(db: Session, comment_id: int, comment_in: CommentUpdate, current_user: User) -> Comment:
        comment = CommentService.get_by_id(db, comment_id)
        if comment.author_id != current_user.id and not current_user.is_superuser:
            raise ForbiddenException("You can only edit your own comments")

        if comment_in.content is not None:
            comment.content = comment_in.content

        db.commit()
        db.refresh(comment)
        return CommentService.get_by_id(db, comment.id)

    @staticmethod
    def delete(db: Session, comment_id: int, current_user: User) -> None:
        comment = CommentService.get_by_id(db, comment_id)
        if comment.author_id != current_user.id and not current_user.is_superuser:
            raise ForbiddenException("You can only delete your own comments")

        db.delete(comment)
        db.commit()

    @staticmethod
    def list_by_post(
        db: Session,
        post_id: int,
        page: int = 1,
        size: int = 50,
    ) -> Tuple[List[Comment], int]:
        """Get top-level comments for a post (threaded replies are nested)."""
        # Verify the post exists
        post = db.query(Post).filter(Post.id == post_id, Post.is_active == True).first()
        if not post:
            raise NotFoundException(f"Post with id {post_id} not found")

        query = CommentService._base_query(db).filter(
            Comment.post_id == post_id,
            Comment.parent_id == None,  # Only top-level comments
        ).order_by(Comment.created_at.desc())

        total = query.count()
        comments = query.offset((page - 1) * size).limit(size).all()
        return comments, total
