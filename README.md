# RealSkill FastAPI Backend

FastAPI backend for **WeldFlow AI / RealSkill**, using **Firebase Authentication** for identity and **Cloud Firestore** for data persistence.

## Architecture

```
Frontend (TanStack Start)  ──►  FastAPI (/api/v1)  ──►  Firestore
         │                              │
         └── Firebase Auth (client) ────┘ verify ID token
```

| Layer | Technology |
|-------|------------|
| API | FastAPI + Uvicorn |
| Auth | Firebase Auth (ID token verification via Admin SDK) |
| Database | Cloud Firestore |
| Roles | Firebase custom claims (`role`, `org_id`) |

## Prerequisites

1. A [Firebase project](https://console.firebase.google.com/) with:
   - **Authentication** enabled (Email/Password or Google)
   - **Cloud Firestore** enabled
2. A **service account key** (Project Settings → Service accounts → Generate new private key)

## Setup

```bash
cd be
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

Edit `.env`:

```env
FIREBASE_PROJECT_ID=your-project-id
GOOGLE_APPLICATION_CREDENTIALS=./serviceAccountKey.json
DEFAULT_ORG_ID=demo-shop
ENABLE_SEED_ENDPOINT=true
CORS_ORIGINS=http://localhost:5173
```

Place your service account JSON as `be/serviceAccountKey.json` (gitignored).

## Firestore security rules (recommended starter)

```javascript
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    // All reads/writes go through FastAPI — deny direct client access for now
    match /{document=**} {
      allow read, write: if false;
    }
  }
}
```

## Seed demo data

Option A — CLI:

```bash
python -m app.seed
```

Option B — HTTP (when `ENABLE_SEED_ENDPOINT=true`):

```bash
curl -X POST http://localhost:8000/api/v1/admin/seed
```

This loads the same lessons, learners, skill tree, and analytics as the frontend mock data.

## Run the server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- Swagger UI: http://localhost:8000/docs
- Health check: http://localhost:8000/api/v1/health

## API endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/api/v1/health` | No | Health check |
| GET | `/api/v1/roles` | No | List shop roles |
| GET | `/api/v1/me` | Yes | Current user profile |
| GET | `/api/v1/lessons` | Optional | Lesson feed (merges user progress if authenticated) |
| GET | `/api/v1/lessons/{id}` | Optional | Single lesson |
| PATCH | `/api/v1/lessons/{id}/progress` | Yes | Update welder progress |
| GET | `/api/v1/skill-tree` | Optional | Skill path tree |
| GET | `/api/v1/learners` | Staff | Dashboard learner roster |
| GET | `/api/v1/analytics/overview` | Staff | Department & activity metrics |
| GET | `/api/v1/progress/me` | Yes | Welder progress stats |
| POST | `/api/v1/admin/seed` | No* | Seed demo data (*dev only) |

**Staff roles:** `instructor`, `foreman`, `admin`, `executive`

## Firebase custom claims

Set roles on users via the Admin SDK (one-time script or Cloud Function):

```python
from firebase_admin import auth

auth.set_custom_user_claims(uid, {
    "role": "admin",      # welder | instructor | creator | foreman | admin | executive
    "org_id": "demo-shop"
})
```

Clients must refresh their ID token after claims change (`user.getIdToken(true)`).

## Frontend integration

Add to `fe/.env`:

```env
VITE_API_URL=http://localhost:8000/api/v1
```

Use the client in `fe/src/lib/api/client.ts`:

```typescript
import { fetchLessons } from "@/lib/api/client";

const lessons = await fetchLessons(firebaseIdToken);
```

Install Firebase on the frontend when ready:

```bash
bun add firebase
```

## Deploy

- **API:** Cloud Run, Railway, Render, or any container host
- **Set env:** `FIREBASE_SERVICE_ACCOUNT_JSON` (full JSON string) or mount credentials file
- **Disable** `ENABLE_SEED_ENDPOINT` in production
