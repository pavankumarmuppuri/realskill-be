from typing import Annotated

from fastapi import APIRouter, Depends

from app.dependencies import get_current_user
from app.firebase import get_firestore_client
from app.models.schemas import ProgressStats, UserProfile
from app.services.firestore import get_user_progress_stats

router = APIRouter(prefix="/progress", tags=["progress"])


@router.get("/me", response_model=ProgressStats)
async def my_progress(
    user: Annotated[UserProfile, Depends(get_current_user)],
) -> ProgressStats:
    db = get_firestore_client()
    return await get_user_progress_stats(db, user.uid)
