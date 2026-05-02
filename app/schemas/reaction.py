from pydantic import BaseModel
from app.models.reaction import ReactionType
from datetime import date, datetime


class ReactionCreate(BaseModel):
    reaction_type:ReactionType


class ReactionResponse(BaseModel):
    id: int
    user_id: int
    post_id: int
    reaction_type: ReactionType
    created_at: datetime

    model_config = {"from_attributes": True}
