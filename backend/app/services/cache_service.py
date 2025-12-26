"""Cache service for Redis operations."""

import logging
from typing import Optional
from app.db.redis_client import redis_client
from app.models.property import Property
from app.config.settings import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class CacheService:
    """Service for caching operations."""

    async def get_property(self, key: str) -> Optional[Property]:
        """Get cached property."""
        try:
            data = await redis_client.get(key)
            if data:
                return Property(**data)
            return None
        except Exception as e:
            logger.error(f"Error getting cached property: {e}")
            return None

    async def set_property(self, key: str, property: Property) -> bool:
        """Cache property data."""
        try:
            return await redis_client.set(
                key,
                property.dict(),
                ttl=settings.CACHE_PROPERTY_TTL
            )
        except Exception as e:
            logger.error(f"Error caching property: {e}")
            return False

    def make_property_key(self, address: str) -> str:
        """Make cache key for property."""
        return redis_client.make_key("property", "addr", address.lower().replace(" ", "_"))


cache_service = CacheService()
