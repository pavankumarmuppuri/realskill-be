from typing import Annotated

from fastapi import Depends, Header, HTTPException, status
from firebase_admin import auth

from app.config import Settings, get_settings
from app.firebase import get_auth_client
from app.models.schemas import UserProfile, UserRole


async def get_current_user(
    authorization: Annotated[str | None, Header()] = None,
    settings: Annotated[Settings, Depends(get_settings)] = None,
) -> UserProfile:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid Authorization header",
        )

    token = authorization.removeprefix("Bearer ").strip()
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing bearer token",
        )

    try:
        decoded = get_auth_client().verify_id_token(token)
    except auth.InvalidIdTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Firebase ID token",
        ) from exc
    except auth.ExpiredIdTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Expired Firebase ID token",
        ) from exc

    uid = decoded["uid"]
    email = decoded.get("email")
    display_name = decoded.get("name") or decoded.get("email", "").split("@")[0]

    role_raw = decoded.get("role")
    org_id = decoded.get("org_id") or settings.default_org_id

    try:
        role = UserRole(role_raw) if role_raw else UserRole.WELDER
    except ValueError:
        role = UserRole.WELDER

    return UserProfile(
        uid=uid,
        email=email,
        display_name=display_name or "User",
        role=role,
        org_id=org_id,
    )


async def get_optional_user(
    authorization: Annotated[str | None, Header()] = None,
    settings: Annotated[Settings, Depends(get_settings)] = None,
) -> UserProfile | None:
    if not authorization:
        return None
    try:
        return await get_current_user(authorization=authorization, settings=settings)
    except HTTPException:
        return None


def require_roles(*allowed: UserRole):
    async def _checker(user: Annotated[UserProfile, Depends(get_current_user)]) -> UserProfile:
        if user.role not in allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{user.role.value}' is not allowed for this action",
            )
        return user

    return _checker
