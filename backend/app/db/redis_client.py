"""Redis client for caching."""

import logging
import json
from typing import Optional, Any
from datetime import datetime
import redis.asyncio as redis
from redis.asyncio import Redis

from app.config.settings import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class DatetimeEncoder(json.JSONEncoder):
    """Custom JSON encoder for datetime objects."""

    def default(self, obj):
        # Handle datetime objects and any Firestore datetime types
        if isinstance(obj, datetime):
            return obj.isoformat()
        # Handle Firestore DatetimeWithNanoseconds (check by class name to avoid import issues)
        if obj.__class__.__name__ == 'DatetimeWithNanoseconds':
            return obj.isoformat()
        return super().default(obj)


class RedisClient:
    """Client for Redis caching operations."""

    _instance: Optional['RedisClient'] = None
    _redis: Optional[Redis] = None

    def __new__(cls):
        """Singleton pattern for Redis client."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    async def connect(self):
        """Initialize Redis connection."""
        if self._redis is None:
            try:
                self._redis = await redis.from_url(
                    settings.REDIS_URL,
                    encoding="utf-8",
                    decode_responses=True
                )
                # Test connection
                await self._redis.ping()
                logger.info("Redis connected successfully")
            except Exception as e:
                logger.error(f"Failed to connect to Redis: {e}")
                raise

    async def disconnect(self):
        """Close Redis connection."""
        if self._redis:
            await self._redis.close()
            self._redis = None
            logger.info("Redis disconnected")

    async def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache.

        Args:
            key: Cache key

        Returns:
            Cached value or None
        """
        try:
            if not self._redis:
                await self.connect()

            value = await self._redis.get(key)
            if value:
                # Try to parse as JSON
                try:
                    return json.loads(value)
                except json.JSONDecodeError:
                    return value
            return None
        except Exception as e:
            logger.error(f"Error getting cache key {key}: {e}")
            return None

    async def set(
        self,
        key: str,
        value: Any,
        ttl: Optional[int] = None
    ) -> bool:
        """
        Set value in cache.

        Args:
            key: Cache key
            value: Value to cache
            ttl: Time to live in seconds

        Returns:
            True if successful
        """
        try:
            if not self._redis:
                await self.connect()

            # Serialize value to JSON if not a string
            if not isinstance(value, str):
                value = json.dumps(value, cls=DatetimeEncoder)

            if ttl:
                await self._redis.setex(key, ttl, value)
            else:
                await self._redis.set(key, value)

            logger.debug(f"Cached key {key} with TTL {ttl}")
            return True
        except Exception as e:
            logger.error(f"Error setting cache key {key}: {e}")
            return False

    async def delete(self, key: str) -> bool:
        """
        Delete key from cache.

        Args:
            key: Cache key

        Returns:
            True if successful
        """
        try:
            if not self._redis:
                await self.connect()

            await self._redis.delete(key)
            logger.debug(f"Deleted cache key {key}")
            return True
        except Exception as e:
            logger.error(f"Error deleting cache key {key}: {e}")
            return False

    async def exists(self, key: str) -> bool:
        """
        Check if key exists in cache.

        Args:
            key: Cache key

        Returns:
            True if exists
        """
        try:
            if not self._redis:
                await self.connect()

            return await self._redis.exists(key) > 0
        except Exception as e:
            logger.error(f"Error checking cache key {key}: {e}")
            return False

    async def get_many(self, keys: list[str]) -> dict[str, Any]:
        """
        Get multiple values from cache.

        Args:
            keys: List of cache keys

        Returns:
            Dictionary of key-value pairs
        """
        try:
            if not self._redis:
                await self.connect()

            values = await self._redis.mget(keys)
            result = {}

            for key, value in zip(keys, values):
                if value:
                    try:
                        result[key] = json.loads(value)
                    except json.JSONDecodeError:
                        result[key] = value

            return result
        except Exception as e:
            logger.error(f"Error getting multiple cache keys: {e}")
            return {}

    async def set_many(
        self,
        mapping: dict[str, Any],
        ttl: Optional[int] = None
    ) -> bool:
        """
        Set multiple values in cache.

        Args:
            mapping: Dictionary of key-value pairs
            ttl: Time to live in seconds

        Returns:
            True if successful
        """
        try:
            if not self._redis:
                await self.connect()

            # Serialize values
            serialized = {}
            for key, value in mapping.items():
                if not isinstance(value, str):
                    serialized[key] = json.dumps(value, cls=DatetimeEncoder)
                else:
                    serialized[key] = value

            # Use pipeline for efficiency
            async with self._redis.pipeline() as pipe:
                for key, value in serialized.items():
                    if ttl:
                        pipe.setex(key, ttl, value)
                    else:
                        pipe.set(key, value)
                await pipe.execute()

            logger.debug(f"Cached {len(mapping)} keys with TTL {ttl}")
            return True
        except Exception as e:
            logger.error(f"Error setting multiple cache keys: {e}")
            return False

    async def increment(self, key: str, amount: int = 1) -> Optional[int]:
        """
        Increment a counter.

        Args:
            key: Cache key
            amount: Amount to increment

        Returns:
            New value or None
        """
        try:
            if not self._redis:
                await self.connect()

            return await self._redis.incrby(key, amount)
        except Exception as e:
            logger.error(f"Error incrementing cache key {key}: {e}")
            return None

    async def clear_pattern(self, pattern: str) -> int:
        """
        Delete all keys matching pattern.

        Args:
            pattern: Key pattern (e.g., "property:*")

        Returns:
            Number of keys deleted
        """
        try:
            if not self._redis:
                await self.connect()

            keys = []
            async for key in self._redis.scan_iter(match=pattern):
                keys.append(key)

            if keys:
                await self._redis.delete(*keys)
                logger.info(f"Deleted {len(keys)} keys matching pattern {pattern}")
                return len(keys)

            return 0
        except Exception as e:
            logger.error(f"Error clearing pattern {pattern}: {e}")
            return 0

    def make_key(self, *parts: str) -> str:
        """
        Create a cache key from parts.

        Args:
            *parts: Key parts to join

        Returns:
            Cache key string
        """
        return ":".join(str(part) for part in parts)

    async def health_check(self) -> bool:
        """
        Check Redis connection health.

        Returns:
            True if healthy
        """
        try:
            if not self._redis:
                await self.connect()

            await self._redis.ping()
            return True
        except Exception as e:
            logger.error(f"Redis health check failed: {e}")
            return False


# Global instance
redis_client = RedisClient()
