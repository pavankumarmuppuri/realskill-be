from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.config import Settings, get_settings
from app.dependencies import get_current_user, get_optional_user, require_roles
from app.firebase import get_firestore_client
from app.models.schemas import Lesson, LessonProgressUpdate, UserProfile, UserRole
from app.services.firestore import get_lesson, list_lessons, update_lesson_progress

router = APIRouter(prefix="/lessons", tags=["lessons"])


@router.get("", response_model=list[Lesson])
async def get_lessons(
    settings: Annotated[Settings, Depends(get_settings)],
    user: Annotated[UserProfile | None, Depends(get_optional_user)] = None,
) -> list[Lesson]:
    db = get_firestore_client()
    org_id = user.org_id if user else settings.default_org_id
    uid = user.uid if user else None
    return await list_lessons(db, org_id, uid)


@router.get("/{lesson_id}", response_model=Lesson)
async def get_lesson_by_id(
    lesson_id: str,
    settings: Annotated[Settings, Depends(get_settings)],
    user: Annotated[UserProfile | None, Depends(get_optional_user)] = None,
) -> Lesson:
    db = get_firestore_client()
    org_id = user.org_id if user else settings.default_org_id
    uid = user.uid if user else None
    lesson = await get_lesson(db, org_id, lesson_id, uid)
    if not lesson:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lesson not found")
    return lesson


@router.patch("/{lesson_id}/progress", response_model=Lesson)
async def patch_lesson_progress(
    lesson_id: str,
    body: LessonProgressUpdate,
    user: Annotated[UserProfile, Depends(get_current_user)],
) -> Lesson:
    db = get_firestore_client()
    lesson = await update_lesson_progress(db, user.org_id, user.uid, lesson_id, body.progress)
    if not lesson:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lesson not found")
    return lesson
