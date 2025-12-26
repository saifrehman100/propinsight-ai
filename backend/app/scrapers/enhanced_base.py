"""Enhanced scraper with search result handling and AI fallback."""

import logging
from typing import Optional, Dict, Any
from app.scrapers.base import BaseScraper, PropertyNotFoundError
from app.scrapers.js_extractors import UNIVERSAL_PROPERTY_EXTRACTOR

logger = logging.getLogger(__name__)


class EnhancedScraper(BaseScraper):
    """Enhanced scraper that handles search results and uses AI fallback."""

    async def scrape_with_search_handling(self, search_url: str) -> Dict[str, Any]:
        """
        Scrape property by first handling search results, then navigating to detail page.
        Falls back to AI extraction if JavaScript extraction fails.
        """
        try:
            logger.info(f"Fetching search URL: {search_url}")

            # First, try to get property detail URL from search results
            property_url = await self._extract_property_url_from_search(search_url)

            if property_url and property_url != search_url:
                logger.info(f"Found property detail URL: {property_url}")
                # Navigate to actual property page
                data = await self.fetch_and_extract_with_browser(
                    property_url,
                    UNIVERSAL_PROPERTY_EXTRACTOR
                )
            else:
                logger.info("No separate detail URL found, trying to extract from search page")
                # Try to extract directly from search results
                data = await self.fetch_and_extract_with_browser(
                    search_url,
                    UNIVERSAL_PROPERTY_EXTRACTOR
                )

            # Validate data
            if not data or not data.get("price"):
                logger.warning(f"JavaScript extraction failed or no price found. Data: {data}")
                logger.info("Attempting AI-based extraction as fallback...")

                # Fallback to AI extraction
                html = await self.fetch_html_with_browser(property_url if property_url else search_url)
                data = await self.extract_property_with_ai(
                    html,
                    property_url if property_url else search_url
                )

            return data

        except Exception as e:
            logger.error(f"Error in enhanced scraping: {e}")
            raise

    async def _extract_property_url_from_search(self, search_url: str) -> Optional[str]:
        """Extract the actual property detail URL from search results page."""

        extract_url_script = """
        () => {
            console.log('[URL EXTRACTOR] Looking for property detail link...');

            // Common selectors for property detail links
            const selectors = [
                'a[href*="/homedetails/"]',           // Zillow
                'a[href*="/property/"]',              // Redfin
                'a[href*="/realestateandhomes-detail/"]', // Realtor.com
                'a.property-link',
                'a[data-testid*="property"]',
                'a[class*="PropertyCard"]',
                'a[class*="property-card"]'
            ];

            for (const selector of selectors) {
                const link = document.querySelector(selector);
                if (link) {
                    const href = link.href;
                    console.log('[URL EXTRACTOR] Found link with selector:', selector);
                    console.log('[URL EXTRACTOR] URL:', href);
                    return href;
                }
            }

            // If no specific selector works, look for first link with property-related path
            const allLinks = Array.from(document.querySelectorAll('a'));
            for (const link of allLinks) {
                const href = link.href;
                if (href && (
                    href.includes('/homedetails/') ||
                    href.includes('/property/') ||
                    href.includes('/realestateandhomes-detail/') ||
                    href.includes('/listing/')
                )) {
                    console.log('[URL EXTRACTOR] Found property link in all links:', href);
                    return href;
                }
            }

            console.log('[URL EXTRACTOR] No property detail URL found');
            return null;
        }
        """

        try:
            result = await self.fetch_and_extract_with_browser(search_url, extract_url_script)

            if result and isinstance(result, str) and result.startswith('http'):
                return result

            return None

        except Exception as e:
            logger.warning(f"Failed to extract property URL from search: {e}")
            return None
