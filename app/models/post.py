from datetime import datetime, timezone
# Added 'Text' to the imports
from sqlalchemy import String, Boolean, DateTime, Integer, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base

class Post(Base):
    __tablename__ = "posts"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    author_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"))
    
    # Removed onupdate here so the creation date stays permanent
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=lambda: datetime.now(timezone.utc)
    )
    
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=lambda: datetime.now(timezone.utc), 
        onupdate=lambda: datetime.now(timezone.utc)
    )
    
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    
    # Relationships
    author: Mapped["User"] = relationship(back_populates="posts")
    comments: Mapped[list["Comment"]] = relationship(back_populates="post", cascade="all, delete-orphan")
    reactions: Mapped[list["Reaction"]] = relationship(back_populates="post", cascade="all, delete-orphan") 
    
    @property
    def like_count(self) -> int:
        return sum(1 for r in self.reactions if r.reaction_type == "like")
    
    @property
    def dislike_count(self) -> int:
        return sum(1 for r in self.reactions if r.reaction_type == "dislike")
    
    @property
    def total_reactions(self) -> int:
        return len(self.reactions)

    @property
    def comment_count(self) -> int:
        return len(self.comments)
