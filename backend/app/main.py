"""FastAPI application entrypoint."""

import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import database
from app.routes import api_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await database.connect_db()
    logger.info("Storage backend: %s", database.get_storage_backend())
    yield
    await database.close_db()


app = FastAPI(
    title="Resume Analyzer API",
    description="Upload resumes, extract structured data, and match against job descriptions.",
    version="1.0.0",
    lifespan=lifespan,
)

origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173",
).split(",")

# Any localhost / 127.0.0.1 port (covers Vite on 5173, 5174, etc.)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in origins if o.strip()],
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.get("/")
async def root():
    return {
        "service": "resume-analyzer-api",
        "docs": "/docs",
        "health": "/health",
        "storage": database.get_storage_backend(),
    }


@app.get("/health")
async def health():
    return {"status": "ok", "storage": database.get_storage_backend()}
