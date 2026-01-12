from fastapi import APIRouter
from app.models.responses import HealthResponse
from app.config import settings

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Check if the API is running."""
    return HealthResponse(
        status="healthy",
        version=settings.version
    )
