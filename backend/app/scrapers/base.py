"""Base scraper class for all property scrapers."""

import logging
import json
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
import httpx
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright, Browser, Page

from app.models.property import Property
from app.models.common import Address, DataSource
import re
from app.config.settings import get_settings
from app.llm.gemini_client import gemini_client

logger = logging.getLogger(__name__)
settings = get_settings()


class ScraperException(Exception):
    """Base exception for scraper errors."""
    pass


class PropertyNotFoundError(ScraperException):
    """Raised when property is not found."""
    pass


class ScraperTimeoutError(ScraperException):
    """Raised when scraper times out."""
    pass


class BaseScraper(ABC):
    """Abstract base class for property scrapers."""

    def __init__(self):
        """Initialize the scraper."""
        self.timeout = settings.SCRAPER_TIMEOUT
        self.max_retries = settings.SCRAPER_MAX_RETRIES
        self.user_agent = settings.USER_AGENT
        self.session: Optional[httpx.AsyncClient] = None
        self.use_browser = False  # Set to True in child classes if Playwright is needed

    @property
    @abstractmethod
    def source(self) -> DataSource:
        """Return the data source identifier."""
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """Return the scraper name."""
        pass

    @property
    @abstractmethod
    def base_url(self) -> str:
        """Return the base URL for the source."""
        pass

    async def __aenter__(self):
        """Async context manager entry."""
        self.session = httpx.AsyncClient(
            timeout=self.timeout,
            headers={"User-Agent": self.user_agent},
            follow_redirects=True
        )
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self.session:
            await self.session.aclose()

    async def fetch_html(self, url: str, retry_count: int = 0) -> str:
        """
        Fetch HTML content from URL with retry logic.

        Args:
            url: URL to fetch
            retry_count: Current retry attempt

        Returns:
            HTML content as string

        Raises:
            ScraperTimeoutError: If request times out
            ScraperException: For other errors
        """
        try:
            if not self.session:
                raise ScraperException("Session not initialized. Use async context manager.")

            logger.info(f"Fetching URL: {url} (attempt {retry_count + 1})")
            response = await self.session.get(url)
            response.raise_for_status()
            return response.text

        except httpx.TimeoutException:
            if retry_count < self.max_retries:
                logger.warning(f"Timeout on {url}, retrying... ({retry_count + 1}/{self.max_retries})")
                return await self.fetch_html(url, retry_count + 1)
            raise ScraperTimeoutError(f"Timeout after {self.max_retries} retries: {url}")

        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                raise PropertyNotFoundError(f"Property not found: {url}")
            raise ScraperException(f"HTTP error {e.response.status_code}: {url}")

        except Exception as e:
            logger.error(f"Error fetching {url}: {str(e)}")
            raise ScraperException(f"Failed to fetch {url}: {str(e)}")

    async def fetch_and_extract_with_browser(self, url: str, extract_script: str, address: Optional[Address] = None) -> Dict[str, Any]:
        """
        Fetch URL and extract data using JavaScript in one go (faster than fetching HTML + parsing).

        Args:
            url: URL to fetch
            extract_script: JavaScript function that returns extracted data

        Returns:
            Extracted data dictionary

        Raises:
            ScraperException: For errors
        """
        browser = None
        context = None
        page = None
        playwright = None

        try:
            logger.info(f"Fetching and extracting from URL: {url}")

            playwright = await async_playwright().start()
            # Launch browser with stealth args
            browser = await playwright.chromium.launch(
                    headless=True,
                    args=[
                        '--no-sandbox',
                        '--disable-setuid-sandbox',
                        '--disable-blink-features=AutomationControlled',
                        '--disable-dev-shm-usage',
                        '--disable-web-security',
                        '--disable-features=IsolateOrigins,site-per-process'
                    ]
                )

            context = await browser.new_context(
                user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                viewport={'width': 1920, 'height': 1080},
                locale='en-US',
                timezone_id='America/New_York',
                extra_http_headers={
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                    'Accept-Language': 'en-US,en;q=0.9',
                    'Accept-Encoding': 'gzip, deflate, br',
                    'DNT': '1',
                    'Connection': 'keep-alive',
                    'Upgrade-Insecure-Requests': '1'
                }
            )

            page = await context.new_page()

            # Suppress Playwright page errors
            page.on("pageerror", lambda exc: None)
            page.on("crash", lambda: None)

            # Inject stealth scripts
            await page.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
                Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4, 5] });
                Object.defineProperty(navigator, 'languages', { get: () => ['en-US', 'en'] });
                window.chrome = { runtime: {} };
            """)

            await page.goto(url, wait_until='domcontentloaded', timeout=45000)
            await page.wait_for_load_state('networkidle', timeout=45000)
            await page.wait_for_timeout(3000)

            # Check for Cloudflare challenge
            body_text = await page.evaluate('() => document.body.innerText')
            if 'cloudflare' in body_text.lower() and 'checking your browser' in body_text.lower():
                logger.info("Cloudflare challenge detected, waiting...")
                await page.wait_for_timeout(10000)

            # Extract data using JavaScript
            data = await page.evaluate(extract_script)

            # Check if we landed on a search results page
            if data.get('is_search_results') and data.get('listing_url'):
                listing_url = data['listing_url']
                logger.info(f"Detected search results page, navigating to listing: {listing_url}")

                # Navigate to the actual listing page
                await page.goto(listing_url, wait_until='domcontentloaded', timeout=45000)
                await page.wait_for_load_state('networkidle', timeout=45000)
                await page.wait_for_timeout(3000)

                # Extract again from the actual listing page
                data = await page.evaluate(extract_script)

            # Validate address if provided
            if address and data.get('price'):
                page_text = await page.evaluate('() => document.body.innerText')
                street_number = re.search(r'^(\d+)', address.street)

                if street_number:
                    num = street_number.group(1)
                    # Check if the page contains the street number
                    if num not in page_text:
                        logger.warning(f"Address mismatch: looking for {address.street} but not found on page")
                        raise ScraperException(f"Address validation failed - {address.street} not found on page")

            logger.info(f"Successfully extracted data from {url}")
            return data

        except Exception as e:
            # Log but don't raise - let finally block run
            logger.error(f"Error fetching {url} with browser: {str(e)}")
            raise ScraperException(f"Failed to fetch {url} with browser: {str(e)}")
        finally:
            # Clean up in reverse order - suppress all errors
            if page:
                try:
                    await page.close()
                except Exception:
                    pass
            if context:
                try:
                    await context.close()
                except Exception:
                    pass
            if browser:
                try:
                    await browser.close()
                except Exception:
                    pass
            if playwright:
                try:
                    await playwright.stop()
                except Exception:
                    pass

    async def fetch_html_with_browser(self, url: str) -> str:
        """
        Fetch HTML content using Playwright browser with Cloudflare bypass.

        Args:
            url: URL to fetch

        Returns:
            HTML content as string

        Raises:
            ScraperException: For errors
        """
        browser = None
        context = None
        page = None
        playwright = None

        try:
            logger.info(f"Fetching URL with browser: {url}")

            playwright = await async_playwright().start()
            # Launch browser with stealth args
            browser = await playwright.chromium.launch(
                    headless=True,
                    args=[
                        '--no-sandbox',
                        '--disable-setuid-sandbox',
                        '--disable-blink-features=AutomationControlled',
                        '--disable-dev-shm-usage',
                        '--disable-web-security',
                        '--disable-features=IsolateOrigins,site-per-process'
                    ]
                )

            # Create context with realistic browser fingerprint
            context = await browser.new_context(
                user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                viewport={'width': 1920, 'height': 1080},
                locale='en-US',
                timezone_id='America/New_York',
                permissions=['geolocation'],
                geolocation={'latitude': 40.7128, 'longitude': -74.0060},
                color_scheme='light',
                extra_http_headers={
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                    'Accept-Language': 'en-US,en;q=0.9',
                    'Accept-Encoding': 'gzip, deflate, br',
                    'DNT': '1',
                    'Connection': 'keep-alive',
                    'Upgrade-Insecure-Requests': '1',
                    'Sec-Fetch-Dest': 'document',
                    'Sec-Fetch-Mode': 'navigate',
                    'Sec-Fetch-Site': 'none',
                    'Cache-Control': 'max-age=0'
                }
            )

            # Create page and add stealth scripts
            page = await context.new_page()

            # Inject scripts to hide automation
            await page.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                });

                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3, 4, 5]
                });

                Object.defineProperty(navigator, 'languages', {
                    get: () => ['en-US', 'en']
                });

                window.chrome = {
                    runtime: {}
                };

                Object.defineProperty(navigator, 'permissions', {
                    get: () => ({
                        query: () => Promise.resolve({ state: 'granted' })
                    })
                });
            """)

            # Navigate with realistic timing
            await page.goto(url, wait_until='domcontentloaded', timeout=45000)

            # Wait for network to be idle
            await page.wait_for_load_state('networkidle', timeout=45000)

            # Additional wait for JavaScript to execute
            await page.wait_for_timeout(3000)

            # Check for Cloudflare challenge
            body_text = await page.evaluate('() => document.body.innerText')
            if 'cloudflare' in body_text.lower() and 'checking your browser' in body_text.lower():
                logger.info("Cloudflare challenge detected, waiting...")
                # Wait up to 10 seconds for challenge to complete
                await page.wait_for_timeout(10000)

            # Get the HTML content
            html = await page.content()

            # Verify we got actual content (not just Cloudflare page)
            if len(html) < 1000 or 'cloudflare' in html.lower()[:500]:
                logger.warning(f"Possible Cloudflare block for {url}")

            logger.info(f"Successfully fetched {url} with browser")
            return html

        except Exception as e:
            logger.error(f"Error fetching {url} with browser: {str(e)}")
            raise ScraperException(f"Failed to fetch {url} with browser: {str(e)}")
        finally:
            # Clean up in reverse order - suppress all errors
            if page:
                try:
                    await page.close()
                except Exception:
                    pass
            if context:
                try:
                    await context.close()
                except Exception:
                    pass
            if browser:
                try:
                    await browser.close()
                except Exception:
                    pass
            if playwright:
                try:
                    await playwright.stop()
                except Exception:
                    pass

    def parse_html(self, html: str) -> BeautifulSoup:
        """
        Parse HTML content with BeautifulSoup.

        Args:
            html: HTML content string

        Returns:
            BeautifulSoup object
        """
        return BeautifulSoup(html, 'html.parser')

    @abstractmethod
    async def scrape_property(self, address: Address) -> Property:
        """
        Scrape property data from the source.

        Args:
            address: Property address to scrape

        Returns:
            Property object with scraped data

        Raises:
            PropertyNotFoundError: If property not found
            ScraperException: For other scraping errors
        """
        pass

    @abstractmethod
    def build_search_url(self, address: Address) -> str:
        """
        Build search URL for the given address.

        Args:
            address: Property address

        Returns:
            Search URL string
        """
        pass

    def extract_text(self, element, default: str = "") -> str:
        """
        Safely extract text from BeautifulSoup element.

        Args:
            element: BeautifulSoup element
            default: Default value if extraction fails

        Returns:
            Extracted text or default
        """
        try:
            return element.get_text(strip=True) if element else default
        except Exception:
            return default

    def extract_number(self, text: str, default: Optional[float] = None) -> Optional[float]:
        """
        Extract numeric value from text.

        Args:
            text: Text containing number
            default: Default value if extraction fails

        Returns:
            Extracted number or default
        """
        try:
            # Remove common characters
            cleaned = text.replace(',', '').replace('$', '').replace('+', '').strip()
            return float(cleaned)
        except (ValueError, AttributeError):
            return default

    def clean_price(self, price_text: str) -> Optional[float]:
        """
        Clean and extract price from text.

        Args:
            price_text: Text containing price

        Returns:
            Price as float or None
        """
        return self.extract_number(price_text)

    async def validate_property(self, property: Property) -> bool:
        """
        Validate scraped property data.

        Args:
            property: Property object to validate

        Returns:
            True if valid, False otherwise
        """
        # Basic validation
        if not property.address:
            logger.error("Property missing address")
            return False

        if not property.financials or not property.financials.price:
            logger.error("Property missing price")
            return False

        if property.financials.price <= 0:
            logger.error("Property has invalid price")
            return False

        return True

    def log_scrape_result(self, address: Address, success: bool, error: Optional[str] = None):
        """
        Log scraping result.

        Args:
            address: Property address
            success: Whether scraping succeeded
            error: Error message if failed
        """
        if success:
            logger.info(f"Successfully scraped {address.full_address} from {self.name}")
        else:
            logger.error(f"Failed to scrape {address.full_address} from {self.name}: {error}")

    async def extract_property_with_ai(self, html: str, url: str) -> Dict[str, Any]:
        """
        Extract property data from HTML using AI.

        Args:
            html: HTML content
            url: Source URL

        Returns:
            Dictionary with extracted property data

        Raises:
            PropertyNotFoundError: If property data cannot be extracted
        """
        try:
            # Clean HTML to reduce token count
            soup = self.parse_html(html)

            # Remove script, style, and other unnecessary tags
            for tag in soup(["script", "style", "nav", "footer", "header", "iframe"]):
                tag.decompose()

            # Get text content
            text_content = soup.get_text(separator='\n', strip=True)

            # Limit content size (Gemini has token limits)
            if len(text_content) > 30000:
                text_content = text_content[:30000]

            prompt = f"""Extract property information from this real estate listing page.

URL: {url}

Page Content:
{text_content}

Extract the following information and return ONLY a valid JSON object with these fields (use null for missing data):
{{
  "price": <number or null>,
  "bedrooms": <number or null>,
  "bathrooms": <number or null>,
  "square_feet": <number or null>,
  "lot_size": <number in acres or null>,
  "year_built": <number or null>,
  "garage_spaces": <number or null>,
  "property_type": "<single_family|condo|townhouse|multi_family|land|other>",
  "status": "<for_sale|sold|pending|for_rent|off_market>",
  "description": "<text or null>",
  "mls_id": "<text or null>",
  "has_pool": <boolean>,
  "has_fireplace": <boolean>,
  "has_ac": <boolean>,
  "has_basement": <boolean>,
  "stories": <number or null>,
  "image_urls": [<array of image URLs>]
}}

IMPORTANT: Return ONLY the JSON object, no other text."""

            response_text = await gemini_client.generate_text(
                prompt=prompt,
                temperature=0.1,
                max_tokens=2048,
                model_type='text'
            )

            # Extract JSON from response
            response_text = response_text.strip()
            if '```json' in response_text:
                json_start = response_text.find('```json') + 7
                json_end = response_text.find('```', json_start)
                response_text = response_text[json_start:json_end].strip()
            elif '```' in response_text:
                json_start = response_text.find('```') + 3
                json_end = response_text.find('```', json_start)
                response_text = response_text[json_start:json_end].strip()

            # Parse JSON
            data = json.loads(response_text)

            # Validate required fields
            if not data.get('price'):
                raise PropertyNotFoundError("Could not extract price")

            logger.info(f"Successfully extracted property data using AI from {url}")
            return data

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse AI response as JSON: {e}")
            logger.debug(f"AI response: {response_text}")
            raise PropertyNotFoundError("Failed to extract property data with AI")
        except Exception as e:
            logger.error(f"Error extracting property with AI: {e}")
            raise PropertyNotFoundError(f"AI extraction failed: {str(e)}")
