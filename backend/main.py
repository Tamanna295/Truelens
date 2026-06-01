"""FastAPI application entrypoint for TrueLens."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import Settings, get_settings
from app.routes import analytics, auth, health, predict_image, predict_news, reports
from app.services.db import close_mongo_connection, connect_to_mongo


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Connect external resources for the application lifecycle."""

    settings = getattr(_app.state, "settings", get_settings())
    await connect_to_mongo(settings)
    try:
        yield
    finally:
        await close_mongo_connection()


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure the FastAPI application."""

    active_settings = settings or get_settings()
    app = FastAPI(
        title=active_settings.app_name,
        version="0.1.0",
        lifespan=lifespan,
    )
    app.state.settings = active_settings
    app.add_middleware(
        CORSMiddleware,
        allow_origins=active_settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(health.router, prefix=active_settings.api_prefix)
    app.include_router(auth.router, prefix=active_settings.api_prefix)
    app.include_router(predict_news.router, prefix=active_settings.api_prefix)
    app.include_router(predict_image.router, prefix=active_settings.api_prefix)
    app.include_router(analytics.router, prefix=active_settings.api_prefix)
    app.include_router(reports.router, prefix=active_settings.api_prefix)

    @app.get("/", tags=["health"])
    async def root() -> dict[str, str]:
        """Return basic links for humans who open the root URL."""

        return {
            "service": active_settings.app_name,
            "docs": "/docs",
            "health": f"{active_settings.api_prefix}/health",
            "readiness": f"{active_settings.api_prefix}/ready",
        }

    return app


app = create_app()
