from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.base import get_db
from app.models.user import User
from app.schemas.reaction import ReactionCreate, ReactionResponse, ReactionSummary
from app.schemas.common import MessageResponse
from app.services.reaction_service import ReactionService
from app.core.dependencies import get_current_active_user

router = APIRouter(prefix="/api/posts/{post_id}/reactions", tags=["Reactions"])


@router.post("/", response_model=ReactionResponse | MessageResponse)
def toggle_reaction(
    post_id: int,
    reaction_in: ReactionCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    """
    Toggle a reaction on a post.
    - First call → creates the reaction
    - Same reaction again → removes it (un-react)
    - Different reaction → switches it
    """
    result = ReactionService.toggle_reaction(db, post_id, reaction_in, current_user)
    if result is None:
        return MessageResponse(message="Reaction removed")
    return result


@router.get("/summary", response_model=ReactionSummary)
def get_reaction_summary(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Get aggregated reaction counts and the current user's reaction for a post."""
    return ReactionService.get_reaction_summary(db, post_id, user_id=current_user.id)
