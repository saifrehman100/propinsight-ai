"""User service for user operations."""

import logging
from typing import Optional
from app.models.user import User
from app.db.firebase_client import firebase_client

logger = logging.getLogger(__name__)


class UserService:
    """Service for user operations."""

    async def create_user(self, user: User) -> str:
        """Create new user."""
        try:
            return firebase_client.create_user(user)
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            raise

    async def get_user(self, user_id: str) -> Optional[User]:
        """Get user by ID."""
        print('nammmmmm')
        return firebase_client.get_user(user_id)

    async def get_user_by_firebase_uid(self, firebase_uid: str) -> Optional[User]:
        """Get user by Firebase UID."""
        print('nammmmmm')
        print(firebase_uid)
        return firebase_client.get_user_by_firebase_uid(firebase_uid)

    async def update_user(self, user_id: str, updates: dict) -> bool:
        """Update user."""
        return firebase_client.update_user(user_id, updates)


user_service = UserService()
