"""Health check endpoints."""

import logging
from fastapi import APIRouter
from app.db.redis_client import redis_client
from app.db.firebase_client import firebase_client

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/health")
async def health_check():
    """Basic health check."""
    return {
        "status": "healthy",
        "service": "PropInsight AI API"
    }


@router.get("/health/detailed")
async def detailed_health_check():
    """Detailed health check with dependency status."""
    status = {
        "api": "healthy",
        "redis": "unknown",
        "firebase": "unknown"
    }

    # Check Redis
    try:
        redis_healthy = await redis_client.health_check()
        status["redis"] = "healthy" if redis_healthy else "unhealthy"
    except Exception as e:
        logger.error(f"Redis health check failed: {e}")
        status["redis"] = "unhealthy"

    # Check Firebase (simplified - just check if initialized)
    try:
        status["firebase"] = "healthy" if firebase_client._initialized else "unhealthy"
    except Exception as e:
        logger.error(f"Firebase health check failed: {e}")
        status["firebase"] = "unhealthy"

    overall_status = "healthy" if all(
        s == "healthy" for s in status.values()
    ) else "degraded"

    return {
        "status": overall_status,
        "components": status
    }
