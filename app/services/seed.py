"""Seed Firestore with demo data matching the frontend mock-data.ts."""

from google.cloud.firestore_v1 import Client

from app.services.firestore import org_ref


LESSONS = [
    {
        "title": "Striking the Arc with E7018 Low-Hydrogen",
        "topic": "Electrode Technique",
        "skill": "SMAW Arc Control",
        "difficulty": "Intermediate",
        "duration": "3:45",
        "xp": 45,
        "image": "lesson-electrode",
        "progress": 0.66,
        "likes": "1.4k",
        "description": (
            "Master the scratch and tap starts for E7018 on DCEP. Keep flux dry, "
            "hold a tight arc length, and avoid the porosity that ruins code-quality structural welds."
        ),
        "takeaways": [
            "Run E7018 on DCEP (electrode positive) for stable penetration",
            'Hold arc length equal to the electrode core diameter (~1/8")',
            "Keep rods in a 250°F rod oven — moisture causes hydrogen cracking",
        ],
    },
    {
        "title": "Vertical-Up 3G Weave on Structural Plate",
        "topic": "Joint Positions",
        "skill": "Out-of-Position Welding",
        "difficulty": "Advanced",
        "duration": "5:12",
        "xp": 70,
        "image": "lesson-vertical",
        "progress": 0.3,
        "likes": "892",
        "description": (
            "Vertical-up with a slight upward triangle weave gives the puddle time to freeze. "
            "Learn travel angle, pause at the toes, and amperage tuning for AWS D1.1 plate tests."
        ),
        "takeaways": [
            "Drop amps 10–15% vs. flat position to control the puddle",
            "Pause at each toe to fuse the sidewall and prevent undercut",
            "5–10° drag angle keeps slag behind the arc, not in the puddle",
        ],
    },
    {
        "title": "Reading the Bead: Porosity, Undercut, Slag",
        "topic": "Weld Inspection",
        "skill": "Visual Inspection",
        "difficulty": "Intermediate",
        "duration": "4:20",
        "xp": 60,
        "image": "lesson-defects",
        "progress": 0.0,
        "likes": "3.1k",
        "description": (
            "The bead tells you what went wrong. Diagnose porosity, undercut, slag inclusions, "
            "and lack of fusion — and trace each one back to amps, arc length, or travel speed."
        ),
        "takeaways": [
            "Porosity = contamination or wet flux — bake rods, clean the joint",
            "Undercut = too much amperage or wrong angle — drop amps, slow down",
            "Slag inclusion = arc too long or chipping skipped between passes",
        ],
    },
    {
        "title": "PPE & Hot Work Safety for SMAW",
        "topic": "Safety Protocol",
        "skill": "Workshop Safety",
        "difficulty": "Beginner",
        "duration": "2:55",
        "xp": 40,
        "image": "lesson-ppe",
        "progress": 0.0,
        "likes": "742",
        "description": (
            "Auto-darkening shade selection, leather coverage, fume extraction, and OSHA hot-work "
            "permit basics. Drawn from ANSI Z49.1 and OSHA 1910.252."
        ),
        "takeaways": [
            "Shade 10 minimum for SMAW under 200A, shade 12+ above",
            "No synthetic clothing — sparks melt through and stick to skin",
            "Hot-work permit + fire watch for 30 minutes after the last arc",
        ],
    },
]

LESSON_IDS = [
    "e7018-arc-strike",
    "vertical-up-3g",
    "weld-defects",
    "ppe-hot-work",
]

LEARNERS = [
    {"name": "Marcus Thorne", "dept": "Structural Fab", "readiness": 24, "status": "At Risk", "initials": "MT"},
    {"name": "Elena Rodriguez", "dept": "Pipe Welding", "readiness": 68, "status": "Off Track", "initials": "ER"},
    {"name": "Priya Natarajan", "dept": "Quality / NDT", "readiness": 91, "status": "On Track", "initials": "PN"},
    {"name": "Tomás Vega", "dept": "Field Service", "readiness": 78, "status": "On Track", "initials": "TV"},
    {"name": "Aiko Tanaka", "dept": "Shipyard", "readiness": 96, "status": "Mastery", "initials": "AT"},
    {"name": "Daniel Okafor", "dept": "Structural Fab", "readiness": 52, "status": "Off Track", "initials": "DO"},
]

SKILL_TREE = {
    "levels": [
        {
            "level": "Beginner",
            "skills": [
                {"name": "Workshop Safety & PPE", "progress": 1, "status": "done"},
                {"name": "Machine Setup & Polarity", "progress": 1, "status": "done"},
                {"name": "Striking & Restarting the Arc", "progress": 1, "status": "done"},
            ],
        },
        {
            "level": "Intermediate",
            "skills": [
                {"name": "1G Flat Stringer Beads", "progress": 0.66, "status": "active"},
                {"name": "2G Horizontal Fillet", "progress": 0.4, "status": "active"},
                {"name": "Bead Profile & Inspection", "progress": 0.0, "status": "available"},
            ],
        },
        {
            "level": "Advanced",
            "skills": [
                {"name": "3G Vertical-Up Plate", "progress": 0, "status": "locked"},
                {"name": "4G Overhead Groove", "progress": 0, "status": "locked"},
                {"name": "AWS D1.1 Plate Certification", "progress": 0, "status": "locked"},
            ],
        },
    ]
}

ANALYTICS = {
    "activity_7d": [38, 52, 47, 61, 58, 72, 84],
    "departments": [
        {"name": "Structural Fabrication", "mastery": 92, "trend": 4.1},
        {"name": "Pipe Welding", "mastery": 68, "trend": -2.3},
        {"name": "Safety & Hot Work", "mastery": 100, "trend": 0.4},
        {"name": "Shipyard Operations", "mastery": 81, "trend": 3.0},
        {"name": "Field Service", "mastery": 74, "trend": 1.2},
        {"name": "Quality / NDT", "mastery": 88, "trend": 2.1},
    ],
}


def seed_demo_data(db: Client, org_id: str) -> dict[str, int]:
    org = org_ref(db, org_id)
    org.set({"name": "Demo Welding Shop", "slug": org_id}, merge=True)

    batch = db.batch()

    for lesson_id, payload in zip(LESSON_IDS, LESSONS, strict=True):
        ref = org.collection("lessons").document(lesson_id)
        batch.set(ref, payload)

    for i, learner in enumerate(LEARNERS):
        ref = org.collection("learners").document(f"learner-{i + 1}")
        batch.set(ref, learner)

    batch.commit()

    org.collection("metadata").document("skill_tree").set(SKILL_TREE)
    org.collection("metadata").document("analytics").set(ANALYTICS)

    return {
        "lessons": len(LESSONS),
        "learners": len(LEARNERS),
    }
