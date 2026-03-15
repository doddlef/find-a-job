"""Top-level router for API v1."""

from fastapi import APIRouter

from app.api.v1.endpoints.applications import router as applications_router
from app.api.v1.endpoints.health import router as health_router

api_router = APIRouter()
api_router.include_router(applications_router)
api_router.include_router(health_router)
