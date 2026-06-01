"""MongoDB connection management for the FastAPI application."""

from __future__ import annotations

from typing import Any

from fastapi import HTTPException, status
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo import ASCENDING

from app.core.config import Settings, get_settings


class MongoDBService:
    """Small lifecycle wrapper around Motor's async MongoDB client."""

    def __init__(self) -> None:
        self.client: AsyncIOMotorClient[Any] | None = None
        self.database: AsyncIOMotorDatabase[Any] | None = None

    async def connect(self, settings: Settings) -> None:
        """Create a MongoDB client without forcing an immediate network call."""

        self.client = AsyncIOMotorClient(
            settings.mongodb_uri,
            serverSelectionTimeoutMS=2_000,
        )
        self.database = self.client[settings.mongodb_db_name]

    async def close(self) -> None:
        """Close the MongoDB client when the app shuts down."""

        if self.client is not None:
            self.client.close()
        self.client = None
        self.database = None

    def get_database(self) -> AsyncIOMotorDatabase[Any]:
        """Return the active database or raise a service-level API error."""

        if self.database is None:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Database is not connected.",
            )
        return self.database

    async def ping(self) -> bool:
        """Return whether the configured MongoDB server is reachable."""

        if self.client is None:
            return False
        try:
            await self.client.admin.command("ping")
        except Exception:
            return False
        return True

    async def ensure_indexes(self) -> None:
        """Create indexes required by authentication workflows."""

        database = self.get_database()
        await database["users"].create_index(
            [("email", ASCENDING)],
            unique=True,
            name="unique_user_email",
        )
        await database["scans"].create_index(
            [("user_id", ASCENDING), ("created_at", ASCENDING)],
            name="user_scan_history",
        )


mongodb_service = MongoDBService()


async def connect_to_mongo(settings: Settings | None = None) -> None:
    """Connect the global MongoDB service."""

    await mongodb_service.connect(settings or get_settings())


async def close_mongo_connection() -> None:
    """Close the global MongoDB service."""

    await mongodb_service.close()


def get_database() -> AsyncIOMotorDatabase[Any]:
    """FastAPI dependency for the active MongoDB database."""

    return mongodb_service.get_database()


async def ping_database() -> bool:
    """Health-check helper that never raises into the health endpoint."""

    return await mongodb_service.ping()
