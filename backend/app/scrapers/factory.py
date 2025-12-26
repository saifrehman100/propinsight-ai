"""Factory pattern for creating scrapers based on country and source."""

import logging
from typing import Optional, List
from app.models.common import Country, DataSource, Address
from app.scrapers.base import BaseScraper

logger = logging.getLogger(__name__)


class ScraperFactory:
    """Factory for creating appropriate scrapers."""

    # Registry of scrapers by country
    _scrapers: dict[Country, List[type[BaseScraper]]] = {}

    @classmethod
    def register(cls, country: Country, scraper_class: type[BaseScraper]):
        """
        Register a scraper class for a country.

        Args:
            country: Country enum value
            scraper_class: Scraper class to register
        """
        if country not in cls._scrapers:
            cls._scrapers[country] = []
        cls._scrapers[country].append(scraper_class)
        logger.info(f"Registered scraper {scraper_class.__name__} for {country.value}")

    @classmethod
    def get_scrapers(cls, country: Country) -> List[BaseScraper]:
        """
        Get all scrapers for a country.

        Args:
            country: Country enum value

        Returns:
            List of scraper instances
        """
        scraper_classes = cls._scrapers.get(country, [])
        return [scraper_class() for scraper_class in scraper_classes]

    @classmethod
    def get_scraper_by_source(cls, source: DataSource) -> Optional[BaseScraper]:
        """
        Get a specific scraper by data source.

        Args:
            source: DataSource enum value

        Returns:
            Scraper instance or None
        """
        for country_scrapers in cls._scrapers.values():
            for scraper_class in country_scrapers:
                scraper = scraper_class()
                if scraper.source == source:
                    return scraper
        return None

    @classmethod
    def get_primary_scraper(cls, country: Country) -> Optional[BaseScraper]:
        """
        Get the primary (first registered) scraper for a country.

        Args:
            country: Country enum value

        Returns:
            Primary scraper instance or None
        """
        scrapers = cls.get_scrapers(country)
        return scrapers[0] if scrapers else None

    @classmethod
    def get_available_sources(cls, country: Country) -> List[DataSource]:
        """
        Get list of available data sources for a country.

        Args:
            country: Country enum value

        Returns:
            List of DataSource enum values
        """
        scrapers = cls.get_scrapers(country)
        return [scraper.source for scraper in scrapers]

    @classmethod
    def is_country_supported(cls, country: Country) -> bool:
        """
        Check if a country is supported.

        Args:
            country: Country enum value

        Returns:
            True if country has registered scrapers
        """
        return country in cls._scrapers and len(cls._scrapers[country]) > 0


def register_all_scrapers():
    """
    Register all available scrapers.
    This function should be called during application startup.
    """
    # Import scrapers to trigger registration
    try:
        # US Scrapers
        from app.scrapers.us.zillow import ZillowScraper
        from app.scrapers.us.redfin import RedfinScraper
        from app.scrapers.us.realtor_com import RealtorComScraper

        # Register US scrapers
        ScraperFactory.register(Country.US, ZillowScraper)
        ScraperFactory.register(Country.US, RedfinScraper)
        ScraperFactory.register(Country.US, RealtorComScraper)

        logger.info("Registered US scrapers")
    except ImportError as e:
        logger.warning(f"Failed to import US scrapers: {e}")

    try:
        # Canada Scrapers
        from app.scrapers.canada.realtor_ca import RealtorCaScraper
        from app.scrapers.canada.housesigma import HouseSigmaScraper
        from app.scrapers.canada.zolo import ZoloScraper
        from app.scrapers.canada.zillow_ca import ZillowCanadaScraper

        # Register Canada scrapers (order matters - tried in sequence)
        ScraperFactory.register(Country.CANADA, ZoloScraper)          # Try Zolo first (Canadian-specific, good for sales)
        ScraperFactory.register(Country.CANADA, ZillowCanadaScraper)  # Then Zillow (major platform, has rentals)
        ScraperFactory.register(Country.CANADA, RealtorCaScraper)     # Then Realtor.ca (official MLS)
        ScraperFactory.register(Country.CANADA, HouseSigmaScraper)    # HouseSigma last (aggregator fallback)

        logger.info("Registered Canada scrapers")
    except ImportError as e:
        logger.warning(f"Failed to import Canada scrapers: {e}")

    # Log registration summary
    for country in Country:
        sources = ScraperFactory.get_available_sources(country)
        logger.info(f"{country.value} scrapers: {[s.value for s in sources]}")


async def scrape_with_fallback(address: Address) -> Optional[dict]:
    """
    Attempt to scrape property using all available scrapers for the country.
    Falls back to next scraper if one fails.

    Args:
        address: Property address

    Returns:
        Property data or None if all scrapers fail
    """
    country = address.country
    scrapers = ScraperFactory.get_scrapers(country)

    if not scrapers:
        logger.error(f"No scrapers available for {country.value}")
        return None

    last_error = None

    for scraper in scrapers:
        try:
            search_url = scraper.build_search_url(address)
            logger.info(f"Attempting to scrape with {scraper.name} - URL: {search_url}")
            async with scraper:
                property_data = await scraper.scrape_property(address)
                if await scraper.validate_property(property_data):
                    source_name = property_data.data_source.value if hasattr(property_data.data_source, 'value') else str(property_data.data_source)
                    logger.info(f"Successfully scraped with {scraper.name} - Price: ${property_data.financials.price}, Source: {source_name}")
                    return property_data.dict()
                else:
                    logger.warning(f"Scraper {scraper.name} returned invalid data")
        except Exception as e:
            last_error = e
            logger.warning(f"Scraper {scraper.name} failed: {type(e).__name__}: {str(e)}")
            continue

    logger.error(f"All scrapers failed for {address.full_address}. Last error: {last_error}")
    return None
