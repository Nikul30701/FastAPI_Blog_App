from pydantic import BaseModel
from app.models.reaction import ReactionType
from datetime import datetime


class ReactionCreate(BaseModel):
    reaction_type: ReactionType


class ReactionResponse(BaseModel):
    id: int
    user_id: int
    post_id: int
    reaction_type: ReactionType
    created_at: datetime

    model_config = {"from_attributes": True}


class ReactionSummary(BaseModel):
    """Aggregated reaction stats for a post."""
    post_id: int
    like_count: int = 0
    dislike_count: int = 0
    total: int = 0
    user_reaction: ReactionType | None = None
