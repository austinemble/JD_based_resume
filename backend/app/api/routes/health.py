"""Health check endpoints."""

from fastapi import APIRouter
from pydantic import BaseModel

from app.config import settings


router = APIRouter()


class HealthResponse(BaseModel):
    """Health check response model."""
    status: str
    version: str


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """
    Check application health status.
    
    Returns:
        HealthResponse: Current health status and version
    """
    return HealthResponse(
        status="healthy",
        version=settings.app_version
    )

