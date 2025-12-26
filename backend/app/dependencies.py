"""FastAPI dependencies for dependency injection."""

import logging
from typing import Optional
from fastapi import Header, HTTPException, Depends
from app.services.user_service import user_service
from app.models.user import User

logger = logging.getLogger(__name__)


async def get_current_user(
    authorization: Optional[str] = Header(None)
) -> Optional[User]:
    """
    Get current user from authorization header.

    Args:
        authorization: Authorization header with Bearer token

    Returns:
        User object or None
    """
    if not authorization:
        return None

    try:
        # Extract token from "Bearer <token>"
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            return None

        # In production, verify Firebase token and get user
        # For now, simplified implementation
        # user = await user_service.get_user_by_firebase_uid(firebase_uid)

        return None  # TODO: Implement Firebase auth verification

    except Exception as e:
        logger.error(f"Error getting current user: {e}")
        return None


async def require_auth(
    user: Optional[User] = Depends(get_current_user)
) -> User:
    """
    Require authentication - raise 401 if not authenticated.

    Args:
        user: Current user from get_current_user dependency

    Returns:
        User object

    Raises:
        HTTPException: If not authenticated
    """
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"}
        )
    return user


def get_property_service():
    """Get property service instance."""
    from app.services.property_service import property_service
    return property_service


def get_ai_service():
    """Get AI service instance."""
    from app.services.ai_service import ai_service
    return ai_service


def get_user_service():
    """Get user service instance."""
    return user_service


def get_cache_service():
    """Get cache service instance."""
    from app.services.cache_service import cache_service
    return cache_service
