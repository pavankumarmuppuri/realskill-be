from enum import Enum

from pydantic import BaseModel, Field


class Difficulty(str, Enum):
    BEGINNER = "Beginner"
    INTERMEDIATE = "Intermediate"
    ADVANCED = "Advanced"


class UserRole(str, Enum):
    WELDER = "welder"
    INSTRUCTOR = "instructor"
    CREATOR = "creator"
    FOREMAN = "foreman"
    ADMIN = "admin"
    EXECUTIVE = "executive"


class SkillStatus(str, Enum):
    DONE = "done"
    ACTIVE = "active"
    AVAILABLE = "available"
    LOCKED = "locked"


class Lesson(BaseModel):
    id: str
    title: str
    topic: str
    skill: str
    difficulty: Difficulty
    duration: str
    xp: int
    image: str
    progress: float = Field(ge=0, le=1, default=0)
    likes: str = "0"
    description: str
    takeaways: list[str] = Field(default_factory=list)


class LessonProgressUpdate(BaseModel):
    progress: float = Field(ge=0, le=1)


class SkillNode(BaseModel):
    name: str
    progress: float = Field(ge=0, le=1)
    status: SkillStatus


class SkillLevel(BaseModel):
    level: str
    skills: list[SkillNode]


class Learner(BaseModel):
    id: str | None = None
    name: str
    dept: str
    readiness: int = Field(ge=0, le=100)
    status: str
    initials: str


class Department(BaseModel):
    name: str
    mastery: int = Field(ge=0, le=100)
    trend: float


class AnalyticsOverview(BaseModel):
    activity_7d: list[int]
    departments: list[Department]
    learners_at_risk: int
    avg_readiness: float


class UserProfile(BaseModel):
    uid: str
    email: str | None = None
    display_name: str
    role: UserRole
    org_id: str


class RoleInfo(BaseModel):
    key: UserRole
    label: str
    desc: str


class ProgressStats(BaseModel):
    streak_days: int
    xp_this_week: int
    bead_mastery_pct: int
    badge_count: int
    activity_7d: list[float]
    weak_techniques: list[dict[str, str | int]]
    certification: dict[str, str] | None = None


class HealthResponse(BaseModel):
    status: str
    firebase_project: str


class InviteRequest(BaseModel):
    email: str
    role: UserRole
    display_name: str | None = None


class InviteResponse(BaseModel):
    uid: str
    email: str
    role: UserRole
    setup_link: str
