"""Resume storage: MongoDB (Motor) with automatic in-memory fallback if Mongo is down."""

from __future__ import annotations

import logging
import os
import uuid
from datetime import datetime
from typing import Any, Optional

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase, AsyncIOMotorCollection

logger = logging.getLogger(__name__)

_client: Optional[AsyncIOMotorClient] = None
_db: Optional[AsyncIOMotorDatabase] = None

# "mongo" | "memory"
_backend: str = "memory"
_memory_store: dict[str, dict[str, Any]] = {}


def get_mongo_url() -> str:
    return os.getenv("MONGODB_URL", "mongodb://localhost:27017")


def get_db_name() -> str:
    return os.getenv("MONGODB_DB_NAME", "resume_analyzer")


def get_storage_backend() -> str:
    return _backend


async def connect_db() -> None:
    """Prefer MongoDB; fall back to in-process dict so the API always starts."""
    global _client, _db, _backend

    if os.getenv("USE_MEMORY_DB", "").lower() in ("1", "true", "yes"):
        _backend = "memory"
        logger.warning("USE_MEMORY_DB=1 — using in-memory storage (data lost on restart).")
        return

    url = get_mongo_url()
    try:
        _client = AsyncIOMotorClient(url, serverSelectionTimeoutMS=4000)
        _db = _client[get_db_name()]
        await _db.command("ping")
        await _db["resumes"].create_index("created_at")
        _backend = "mongo"
        logger.info("MongoDB connected at %s", url.split("@")[-1] if "@" in url else url)
    except Exception as e:
        logger.warning(
            "MongoDB not available (%s). Using in-memory storage; uploads still work. "
            "Data resets when the server stops. Install/start Mongo or set MONGODB_URL.",
            e,
        )
        _backend = "memory"
        if _client is not None:
            _client.close()
            _client = None
            _db = None


async def close_db() -> None:
    global _client, _db, _memory_store
    if _client is not None:
        _client.close()
        _client = None
        _db = None
    if _backend == "memory":
        _memory_store.clear()


def get_collection() -> AsyncIOMotorCollection:
    if _db is None:
        raise RuntimeError("MongoDB not connected")
    return _db["resumes"]


async def insert_resume(document: dict[str, Any]) -> str:
    document["created_at"] = datetime.utcnow()
    if _backend == "memory":
        rid = uuid.uuid4().hex
        doc = {**document, "_id": rid}
        _memory_store[rid] = doc
        return rid

    col = get_collection()
    result = await col.insert_one(document)
    return str(result.inserted_id)


async def list_resumes(limit: int = 50) -> list[dict[str, Any]]:
    if _backend == "memory":
        items = sorted(
            _memory_store.values(),
            key=lambda x: x.get("created_at") or datetime.min,
            reverse=True,
        )[:limit]
        return [{**d, "_id": str(d["_id"])} for d in items]

    col = get_collection()
    cursor = col.find().sort("created_at", -1).limit(limit)
    items: list[dict[str, Any]] = []
    async for doc in cursor:
        doc["_id"] = str(doc["_id"])
        items.append(doc)
    return items


async def get_resume(resume_id: str) -> Optional[dict[str, Any]]:
    if _backend == "memory":
        doc = _memory_store.get(resume_id)
        if not doc:
            return None
        return {**doc, "_id": str(doc["_id"])}

    from bson import ObjectId
    from bson.errors import InvalidId

    col = get_collection()
    try:
        oid = ObjectId(resume_id)
    except InvalidId:
        return None
    doc = await col.find_one({"_id": oid})
    if doc:
        doc["_id"] = str(doc["_id"])
    return doc


async def update_resume_analysis(resume_id: str, analysis: dict[str, Any]) -> bool:
    if _backend == "memory":
        if resume_id not in _memory_store:
            return False
        _memory_store[resume_id]["last_analysis"] = analysis
        _memory_store[resume_id]["updated_at"] = datetime.utcnow()
        return True

    from bson import ObjectId
    from bson.errors import InvalidId

    col = get_collection()
    try:
        oid = ObjectId(resume_id)
    except InvalidId:
        return False
    result = await col.update_one(
        {"_id": oid},
        {"$set": {"last_analysis": analysis, "updated_at": datetime.utcnow()}},
    )
    return result.modified_count > 0 or result.matched_count > 0
