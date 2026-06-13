from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.firebase import init_firebase
from app.routers import admin, analytics, auth, learners, lessons, progress


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_firebase()
    yield


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title="RealSkill API",
        description="FastAPI backend for WeldFlow AI — Firebase Auth + Firestore",
        version="0.1.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(auth.router, prefix="/api/v1")
    app.include_router(lessons.router, prefix="/api/v1")
    app.include_router(learners.router, prefix="/api/v1")
    app.include_router(analytics.router, prefix="/api/v1")
    app.include_router(progress.router, prefix="/api/v1")
    app.include_router(admin.router, prefix="/api/v1")

    @app.get("/")
    async def root():
        return {
            "name": "RealSkill API",
            "docs": "/docs",
            "health": "/api/v1/health",
        }

    return app


app = create_app()
