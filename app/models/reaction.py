from datetime import datetime, timezone
from enum import Enum as PyEnum
from sqlalchemy import String, DateTime, Integer, ForeignKey, UniqueConstraint, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base


class ReactionType(str, PyEnum):
    LIKE = "like"
    DISLIKE = "dislike"


class Reaction(Base):
    __tablename__ = "reactions"

    # One reaction per user per post
    __table_args__ = (
        UniqueConstraint("user_id", "post_id", name="uq_user_post_reaction"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    reaction_type: Mapped[str] = mapped_column(
        Enum(ReactionType), nullable=False
    )
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"))
    post_id: Mapped[int] = mapped_column(Integer, ForeignKey("posts.id"))

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    user: Mapped["User"] = relationship(back_populates="reactions")
    post: Mapped["Post"] = relationship(back_populates="reactions")

    def __repr__(self) -> str:
        return f"<Reaction(id={self.id}, type={self.reaction_type}, post_id={self.post_id})>"
