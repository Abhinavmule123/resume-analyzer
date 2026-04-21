from fastapi import APIRouter

from app.routes import analyze, history, upload

api_router = APIRouter()
api_router.include_router(upload.router, tags=["upload"])
api_router.include_router(analyze.router, tags=["analyze"])
api_router.include_router(history.router, tags=["history"])
