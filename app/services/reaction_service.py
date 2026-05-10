from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.models.reaction import Reaction, ReactionType
from app.models.post import Post
from app.models.user import User
from app.schemas.reaction import ReactionCreate
from app.core.exceptions import NotFoundException, ConflictException


class ReactionService:
    @staticmethod
    def toggle_reaction(db: Session, post_id: int, reaction_in: ReactionCreate, user: User) -> Optional[Reaction]:
        """
        Toggle a reaction on a post:
        - If no existing reaction → create it
        - If same reaction type exists → remove it (un-react)
        - If different reaction type exists → switch it
        Returns the reaction or None if removed.
        """
        post = db.query(Post).filter(Post.id == post_id, Post.is_active == True).first()
        if not post:
            raise NotFoundException(f"Post with id {post_id} not found")

        existing = db.query(Reaction).filter(
            Reaction.user_id == user.id,
            Reaction.post_id == post_id,
        ).first()

        if existing:
            if existing.reaction_type == reaction_in.reaction_type.value:
                # Same reaction → remove (un-react)
                db.delete(existing)
                db.commit()
                return None
            else:
                # Different reaction → switch
                existing.reaction_type = reaction_in.reaction_type.value
                db.commit()
                db.refresh(existing)
                return existing
        else:
            # New reaction
            reaction = Reaction(
                reaction_type=reaction_in.reaction_type.value,
                user_id=user.id,
                post_id=post_id,
            )
            db.add(reaction)
            db.commit()
            db.refresh(reaction)
            return reaction

    @staticmethod
    def get_user_reaction(db: Session, post_id: int, user_id: int) -> Optional[Reaction]:
        return db.query(Reaction).filter(
            Reaction.user_id == user_id,
            Reaction.post_id == post_id,
        ).first()

    @staticmethod
    def get_reaction_summary(db: Session, post_id: int, user_id: Optional[int] = None) -> dict:
        """Get aggregated reaction counts and optionally the current user's reaction."""
        post = db.query(Post).filter(Post.id == post_id, Post.is_active == True).first()
        if not post:
            raise NotFoundException(f"Post with id {post_id} not found")

        like_count = db.query(Reaction).filter(
            Reaction.post_id == post_id,
            Reaction.reaction_type == ReactionType.LIKE.value,
        ).count()

        dislike_count = db.query(Reaction).filter(
            Reaction.post_id == post_id,
            Reaction.reaction_type == ReactionType.DISLIKE.value,
        ).count()

        user_reaction = None
        if user_id:
            existing = ReactionService.get_user_reaction(db, post_id, user_id)
            if existing:
                user_reaction = existing.reaction_type

        return {
            "post_id": post_id,
            "like_count": like_count,
            "dislike_count": dislike_count,
            "total": like_count + dislike_count,
            "user_reaction": user_reaction,
        }
