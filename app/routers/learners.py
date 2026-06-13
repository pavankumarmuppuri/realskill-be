from typing import Annotated

from fastapi import APIRouter, Depends

from app.dependencies import require_roles
from app.firebase import get_firestore_client
from app.models.schemas import Learner, UserProfile, UserRole
from app.services.firestore import list_learners

router = APIRouter(prefix="/learners", tags=["learners"])

StaffRoles = require_roles(
    UserRole.INSTRUCTOR,
    UserRole.FOREMAN,
    UserRole.ADMIN,
    UserRole.EXECUTIVE,
)


@router.get("", response_model=list[Learner])
async def get_learners(
    user: Annotated[UserProfile, Depends(StaffRoles)],
) -> list[Learner]:
    db = get_firestore_client()
    return await list_learners(db, user.org_id)
