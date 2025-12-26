"""Property service for orchestrating property operations."""

import logging
from typing import Optional, List, Dict, Any
from datetime import datetime, timezone

from app.models.property import Property, PropertyAnalysis, PropertyComparable
from app.models.common import Address, Country
from app.scrapers.factory import ScraperFactory, scrape_with_fallback
from app.db.firebase_client import firebase_client
from app.db.redis_client import redis_client
from app.services.cache_service import CacheService
from app.config.settings import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class PropertyService:
    """Service for property-related operations."""

    def __init__(self):
        """Initialize property service."""
        self.cache = CacheService()

    async def search_property(
        self,
        address: Address,
        use_cache: bool = True
    ) -> Optional[Property]:
        """
        Search for a property by address.

        Args:
            address: Property address
            use_cache: Whether to use cached data

        Returns:
            Property object or None
        """
        try:
            # Check cache first
            if use_cache:
                cache_key = self.cache.make_property_key(address.full_address)
                cached = await self.cache.get_property(cache_key)
                if cached and self._is_property_fresh(cached):
                    logger.info(f"Fresh property found in cache: {cache_key}")
                    return cached
                elif cached:
                    logger.info(f"Cached property is stale, will refresh")

            # Check Firebase for existing property
            filters = {}
            if address.city:
                filters['address.city'] = address.city
            if address.state:
                filters['address.state'] = address.state
            if address.street:
                filters['address.street'] = address.street
            if address.country:
                filters['address.country'] = address.country
            if address.postal_code:
                filters['address.postal_code'] = address.postal_code

            existing_properties = firebase_client.find_properties(filters, limit=1, offset=0)
            if existing_properties:
                existing_property = existing_properties[0]
                # Check if data is fresh
                if self._is_property_fresh(existing_property):
                    logger.info(f"Found fresh property in database: {existing_property.id}")
                    # Cache it
                    if use_cache:
                        cache_key = self.cache.make_property_key(address.full_address)
                        await self.cache.set_property(cache_key, existing_property)
                    return existing_property
                else:
                    logger.info(f"Found stale property in database, will re-scrape")
                    # We'll re-scrape below and update this property

            # Scrape property data
            logger.info(f"Scraping property: {address.full_address}")
            property_data = await scrape_with_fallback(address)

            if not property_data:
                logger.warning(f"No data found for property: {address.full_address}")
                return None

            # Convert to Property model
            property_obj = Property(**property_data)
            property_obj.last_scraped = datetime.now(timezone.utc)

            # Save or update in database
            if existing_properties:
                # Update existing property
                property_id = existing_properties[0].id
                property_obj.id = property_id
                firebase_client.update_property(property_id, property_obj.dict())
                logger.info(f"Updated existing property: {property_id}")
            else:
                # Create new property
                property_id = firebase_client.create_property(property_obj)
                property_obj.id = property_id
                logger.info(f"Created new property: {property_id}")

            # Cache the property
            if use_cache:
                cache_key = self.cache.make_property_key(address.full_address)
                await self.cache.set_property(cache_key, property_obj)

            logger.info(f"Property scraped and saved: {property_id}")
            return property_obj

        except Exception as e:
            logger.error(f"Error searching property: {e}")
            raise

    async def get_property(self, property_id: str, force_refresh: bool = False) -> Optional[Property]:
        """
        Get property by ID.

        Args:
            property_id: Property ID
            force_refresh: Force re-scraping even if data exists

        Returns:
            Property object or None
        """
        try:
            # Check cache (unless force refresh)
            if not force_refresh:
                cache_key = f"property:{property_id}"
                cached = await self.cache.get_property(cache_key)
                if cached:
                    # Check if cached data is fresh
                    if self._is_property_fresh(cached):
                        return cached
                    else:
                        logger.info(f"Cached property {property_id} is stale, will refresh")

            # Get from database
            property_obj = firebase_client.get_property(property_id)

            if property_obj and not force_refresh:
                # Check if database data is fresh
                if self._is_property_fresh(property_obj):
                    # Cache it
                    cache_key = f"property:{property_id}"
                    await self.cache.set_property(cache_key, property_obj)
                    return property_obj
                else:
                    logger.info(f"Property {property_id} data is stale ({property_obj.last_scraped}), re-scraping...")

            # Data is stale or doesn't exist - re-scrape
            if property_obj:
                # We have the address from existing property
                logger.info(f"Re-scraping property: {property_obj.address.full_address}")
                property_data = await scrape_with_fallback(property_obj.address)

                if property_data:
                    # Update existing property with fresh data
                    updated_property = Property(**property_data)
                    updated_property.id = property_id
                    updated_property.last_scraped = datetime.now(timezone.utc)

                    # Update in database
                    firebase_client.update_property(property_id, updated_property.dict())

                    # Update cache
                    cache_key = f"property:{property_id}"
                    await self.cache.set_property(cache_key, updated_property)

                    logger.info(f"Property {property_id} refreshed successfully")
                    return updated_property
                else:
                    logger.warning(f"Re-scraping failed, returning stale data")
                    return property_obj

            return property_obj

        except Exception as e:
            logger.error(f"Error getting property {property_id}: {e}")
            return None

    def _is_property_fresh(self, property_obj: Property) -> bool:
        """
        Check if property data is fresh enough.

        Args:
            property_obj: Property to check

        Returns:
            True if data is fresh, False if stale
        """
        if not property_obj.last_scraped:
            # No timestamp - consider stale
            return False

        # Use timezone-aware datetime for comparison
        now = datetime.now(timezone.utc)

        # Ensure last_scraped is timezone-aware
        last_scraped = property_obj.last_scraped
        if last_scraped.tzinfo is None:
            # If naive, assume UTC
            last_scraped = last_scraped.replace(tzinfo=timezone.utc)

        age_seconds = (now - last_scraped).total_seconds()
        is_fresh = age_seconds < settings.PROPERTY_FRESHNESS_THRESHOLD

        if not is_fresh:
            logger.info(f"Property data is {age_seconds/3600:.1f} hours old (threshold: {settings.PROPERTY_FRESHNESS_THRESHOLD/3600} hours)")

        return is_fresh

    async def find_properties(
        self,
        filters: Dict[str, Any],
        limit: int = 20,
        offset: int = 0
    ) -> List[Property]:
        """
        Find properties matching filters.

        Args:
            filters: Search filters
            limit: Results limit
            offset: Results offset

        Returns:
            List of Property objects
        """
        try:
            properties = firebase_client.find_properties(
                filters=filters,
                limit=limit,
                offset=offset
            )
            return properties

        except Exception as e:
            logger.error(f"Error finding properties: {e}")
            return []

    async def update_property(
        self,
        property_id: str,
        updates: Dict[str, Any]
    ) -> bool:
        """
        Update property data.

        Args:
            property_id: Property ID
            updates: Fields to update

        Returns:
            True if successful
        """
        try:
            success = firebase_client.update_property(property_id, updates)

            if success:
                # Invalidate cache
                cache_key = f"property:{property_id}"
                await redis_client.delete(cache_key)

            return success

        except Exception as e:
            logger.error(f"Error updating property {property_id}: {e}")
            return False

    async def find_comparables(
        self,
        property: Property,
        count: int = 5,
        radius_miles: float = 1.0,
        max_price_diff_pct: float = 20.0
    ) -> List[PropertyComparable]:
        """
        Find comparable properties.

        Args:
            property: Subject property
            count: Number of comparables to find
            radius_miles: Search radius in miles
            max_price_diff_pct: Maximum price difference percentage

        Returns:
            List of PropertyComparable objects
        """
        try:
            # Build filters for comparable search
            min_price = property.financials.price * (1 - max_price_diff_pct / 100)
            max_price = property.financials.price * (1 + max_price_diff_pct / 100)

            filters = {
                'address.city': property.address.city,
                'address.state': property.address.state,
                'property_type': property.property_type,
                'status': 'sold',  # Look for sold properties for comparables
            }

            # Get properties
            properties = await self.find_properties(filters, limit=count * 2)

            # Filter by price range and calculate similarity
            comparables = []
            for comp_property in properties:
                if comp_property.id == property.id:
                    continue

                if not (min_price <= comp_property.financials.price <= max_price):
                    continue

                # Calculate similarity score
                similarity = self._calculate_similarity(property, comp_property)

                # Calculate distance (simplified - in production use geolocation)
                distance = 0.5  # Placeholder

                comparables.append(PropertyComparable(
                    property=comp_property,
                    distance=distance,
                    similarity_score=similarity
                ))

            # Sort by similarity score
            comparables.sort(key=lambda x: x.similarity_score, reverse=True)

            return comparables[:count]

        except Exception as e:
            logger.error(f"Error finding comparables: {e}")
            return []

    def _calculate_similarity(
        self,
        property1: Property,
        property2: Property
    ) -> float:
        """
        Calculate similarity score between two properties.

        Args:
            property1: First property
            property2: Second property

        Returns:
            Similarity score (0-1)
        """
        score = 0.0
        factors = 0

        # Compare bedrooms
        if property1.features.bedrooms and property2.features.bedrooms:
            bed_diff = abs(property1.features.bedrooms - property2.features.bedrooms)
            score += max(0, 1 - bed_diff * 0.2)
            factors += 1

        # Compare bathrooms
        if property1.features.bathrooms and property2.features.bathrooms:
            bath_diff = abs(property1.features.bathrooms - property2.features.bathrooms)
            score += max(0, 1 - bath_diff * 0.2)
            factors += 1

        # Compare square footage
        if property1.features.square_feet and property2.features.square_feet:
            sqft_diff_pct = abs(
                property1.features.square_feet - property2.features.square_feet
            ) / property1.features.square_feet
            score += max(0, 1 - sqft_diff_pct)
            factors += 1

        # Compare age
        if property1.features.year_built and property2.features.year_built:
            age_diff = abs(property1.features.year_built - property2.features.year_built)
            score += max(0, 1 - age_diff * 0.02)
            factors += 1

        return score / factors if factors > 0 else 0.0

    async def refresh_property_data(self, property_id: str) -> Optional[Property]:
        """
        Refresh property data by re-scraping.

        Args:
            property_id: Property ID

        Returns:
            Updated Property object or None
        """
        try:
            # Get existing property
            property_obj = await self.get_property(property_id)
            if not property_obj:
                return None

            # Re-scrape
            updated_data = await scrape_with_fallback(property_obj.address)
            if not updated_data:
                return None

            # Update in database
            updates = updated_data
            updates['last_scraped'] = datetime.utcnow()
            await self.update_property(property_id, updates)

            # Get updated property
            return await self.get_property(property_id)

        except Exception as e:
            logger.error(f"Error refreshing property {property_id}: {e}")
            return None


# Global instance
property_service = PropertyService()
