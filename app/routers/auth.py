from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.config import Settings, get_settings
from app.dependencies import get_current_user, get_optional_user, require_roles
from app.firebase import get_firestore_client
from app.models.schemas import HealthResponse, RoleInfo, UserProfile, UserRole
from app.services.firestore import get_roles

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health(settings: Annotated[Settings, Depends(get_settings)]) -> HealthResponse:
    return HealthResponse(status="ok", firebase_project=settings.firebase_project_id)


@router.get("/me", response_model=UserProfile)
async def me(user: Annotated[UserProfile, Depends(get_current_user)]) -> UserProfile:
    return user


@router.get("/roles", response_model=list[RoleInfo])
async def roles() -> list[RoleInfo]:
    return get_roles()
