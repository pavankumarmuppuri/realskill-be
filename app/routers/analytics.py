from typing import Annotated

from fastapi import APIRouter, Depends

from app.config import Settings, get_settings
from app.dependencies import get_optional_user, require_roles
from app.firebase import get_firestore_client
from app.models.schemas import AnalyticsOverview, SkillLevel, UserProfile, UserRole
from app.services.firestore import get_analytics, get_skill_tree

router = APIRouter(tags=["analytics"])

StaffRoles = require_roles(
    UserRole.FOREMAN,
    UserRole.ADMIN,
    UserRole.EXECUTIVE,
    UserRole.INSTRUCTOR,
)


@router.get("/skill-tree", response_model=list[SkillLevel])
async def skill_tree(
    settings: Annotated[Settings, Depends(get_settings)],
    user: Annotated[UserProfile | None, Depends(get_optional_user)] = None,
) -> list[SkillLevel]:
    db = get_firestore_client()
    org_id = user.org_id if user else settings.default_org_id
    return await get_skill_tree(db, org_id)


@router.get("/analytics/overview", response_model=AnalyticsOverview)
async def analytics_overview(
    user: Annotated[UserProfile, Depends(StaffRoles)],
) -> AnalyticsOverview:
    db = get_firestore_client()
    return await get_analytics(db, user.org_id)
