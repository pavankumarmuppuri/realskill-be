from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from firebase_admin import auth as firebase_auth

from app.config import Settings, get_settings
from app.dependencies import require_roles
from app.firebase import get_auth_client, get_firestore_client
from app.models.schemas import InviteRequest, InviteResponse, UserProfile, UserRole
from app.services.seed import seed_demo_data

router = APIRouter(prefix="/admin", tags=["admin"])

INVITE_ROLES = {UserRole.WELDER, UserRole.INSTRUCTOR}


@router.post("/seed")
async def seed(
    settings: Annotated[Settings, Depends(get_settings)],
) -> dict[str, str | int]:
    if not settings.enable_seed_endpoint:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Seed endpoint is disabled. Set ENABLE_SEED_ENDPOINT=true in .env",
        )

    db = get_firestore_client()
    counts = seed_demo_data(db, settings.default_org_id)
    return {"status": "seeded", "org_id": settings.default_org_id, **counts}


@router.post("/invite", response_model=InviteResponse)
async def invite_user(
    body: InviteRequest,
    admin: Annotated[UserProfile, Depends(require_roles(UserRole.ADMIN))],
) -> InviteResponse:
    if body.role not in INVITE_ROLES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Admins can only invite welders and instructors",
        )

    email = body.email.strip().lower()
    if not email or "@" not in email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A valid email address is required",
        )

    auth_client = get_auth_client()

    try:
        existing = auth_client.get_user_by_email(email)
        uid = existing.uid
        if body.display_name and body.display_name.strip():
            auth_client.update_user(uid, display_name=body.display_name.strip())
    except firebase_auth.UserNotFoundError:
        create_kwargs: dict[str, str] = {"email": email}
        if body.display_name and body.display_name.strip():
            create_kwargs["display_name"] = body.display_name.strip()
        created = auth_client.create_user(**create_kwargs)
        uid = created.uid

    auth_client.set_custom_user_claims(
        uid,
        {"role": body.role.value, "org_id": admin.org_id},
    )

    setup_link = auth_client.generate_password_reset_link(email)

    return InviteResponse(
        uid=uid,
        email=email,
        role=body.role,
        setup_link=setup_link,
    )
