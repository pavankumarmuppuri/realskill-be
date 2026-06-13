from google.cloud.firestore_v1 import Client

from app.config import get_settings
from app.models.schemas import (
    AnalyticsOverview,
    Department,
    Learner,
    Lesson,
    ProgressStats,
    RoleInfo,
    SkillLevel,
    UserRole,
)


def org_ref(db: Client, org_id: str):
    return db.collection("organizations").document(org_id)


def lessons_collection(db: Client, org_id: str):
    return org_ref(db, org_id).collection("lessons")


def learners_collection(db: Client, org_id: str):
    return org_ref(db, org_id).collection("learners")


def user_progress_collection(db: Client, uid: str):
    return db.collection("users").document(uid).collection("progress")


def _doc_to_lesson(doc_id: str, data: dict, user_progress: float | None = None) -> Lesson:
    progress = user_progress if user_progress is not None else data.get("progress", 0)
    return Lesson(
        id=doc_id,
        title=data["title"],
        topic=data["topic"],
        skill=data["skill"],
        difficulty=data["difficulty"],
        duration=data["duration"],
        xp=data["xp"],
        image=data["image"],
        progress=progress,
        likes=data.get("likes", "0"),
        description=data["description"],
        takeaways=data.get("takeaways", []),
    )


async def list_lessons(db: Client, org_id: str, uid: str | None = None) -> list[Lesson]:
    docs = lessons_collection(db, org_id).stream()
    progress_map: dict[str, float] = {}

    if uid:
        for pdoc in user_progress_collection(db, uid).stream():
            progress_map[pdoc.id] = pdoc.to_dict().get("progress", 0)

    lessons: list[Lesson] = []
    for doc in docs:
        data = doc.to_dict() or {}
        lessons.append(_doc_to_lesson(doc.id, data, progress_map.get(doc.id)))
    return sorted(lessons, key=lambda l: l.title)


async def get_lesson(
    db: Client, org_id: str, lesson_id: str, uid: str | None = None
) -> Lesson | None:
    doc = lessons_collection(db, org_id).document(lesson_id).get()
    if not doc.exists:
        return None

    user_progress = None
    if uid:
        pdoc = user_progress_collection(db, uid).document(lesson_id).get()
        if pdoc.exists:
            user_progress = (pdoc.to_dict() or {}).get("progress", 0)

    return _doc_to_lesson(doc.id, doc.to_dict() or {}, user_progress)


async def update_lesson_progress(
    db: Client, org_id: str, uid: str, lesson_id: str, progress: float
) -> Lesson | None:
    lesson = await get_lesson(db, org_id, lesson_id)
    if not lesson:
        return None

    user_progress_collection(db, uid).document(lesson_id).set(
        {"progress": progress, "lesson_id": lesson_id, "org_id": org_id},
        merge=True,
    )
    return await get_lesson(db, org_id, lesson_id, uid)


async def list_learners(db: Client, org_id: str) -> list[Learner]:
    docs = learners_collection(db, org_id).stream()
    return [
        Learner(
            id=doc.id,
            name=data["name"],
            dept=data["dept"],
            readiness=data["readiness"],
            status=data["status"],
            initials=data["initials"],
        )
        for doc in docs
        for data in [doc.to_dict() or {}]
    ]


async def get_skill_tree(db: Client, org_id: str) -> list[SkillLevel]:
    doc = org_ref(db, org_id).collection("metadata").document("skill_tree").get()
    if not doc.exists:
        return []
    data = doc.to_dict() or {}
    return [SkillLevel.model_validate(level) for level in data.get("levels", [])]


async def get_analytics(db: Client, org_id: str) -> AnalyticsOverview:
    doc = org_ref(db, org_id).collection("metadata").document("analytics").get()
    learners = await list_learners(db, org_id)

    if not doc.exists:
        at_risk = sum(1 for l in learners if l.status in ("At Risk", "Off Track"))
        avg = sum(l.readiness for l in learners) / len(learners) if learners else 0
        return AnalyticsOverview(
            activity_7d=[0] * 7,
            departments=[],
            learners_at_risk=at_risk,
            avg_readiness=round(avg, 1),
        )

    data = doc.to_dict() or {}
    departments = [Department.model_validate(d) for d in data.get("departments", [])]
    at_risk = sum(1 for l in learners if l.status in ("At Risk", "Off Track"))
    avg = sum(l.readiness for l in learners) / len(learners) if learners else 0

    return AnalyticsOverview(
        activity_7d=data.get("activity_7d", [0] * 7),
        departments=departments,
        learners_at_risk=at_risk,
        avg_readiness=round(avg, 1),
    )


async def get_user_progress_stats(db: Client, uid: str) -> ProgressStats:
    doc = db.collection("users").document(uid).collection("stats").document("current").get()
    if not doc.exists:
        return ProgressStats(
            streak_days=0,
            xp_this_week=0,
            bead_mastery_pct=0,
            badge_count=0,
            activity_7d=[0.0] * 7,
            weak_techniques=[],
            certification=None,
        )
    return ProgressStats.model_validate(doc.to_dict())


def get_roles() -> list[RoleInfo]:
    return [
        RoleInfo(key=UserRole.WELDER, label="Welder", desc="Swipe, practice, master, certify."),
        RoleInfo(
            key=UserRole.INSTRUCTOR,
            label="Instructor",
            desc="Assign, review weld photos, intervene.",
        ),
        RoleInfo(
            key=UserRole.CREATOR,
            label="Content Creator",
            desc="Generate lessons from WPS docs.",
        ),
        RoleInfo(key=UserRole.FOREMAN, label="Foreman", desc="Crew readiness & skill gaps."),
        RoleInfo(key=UserRole.ADMIN, label="Shop Admin", desc="Users, AWS certs, integrations."),
        RoleInfo(key=UserRole.EXECUTIVE, label="Executive", desc="Health, risk, training ROI."),
    ]
