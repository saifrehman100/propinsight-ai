"""Zillow scraper for Canadian properties."""
import logging
from datetime import datetime, timezone
from urllib.parse import quote
from app.models.property import Property, PropertyFeatures, PropertyFinancials, PropertyDetails
from app.models.common import Address, DataSource, PropertyStatus, PropertyType, Currency, ImageMetadata
from app.scrapers.base import BaseScraper, PropertyNotFoundError
from app.scrapers.js_extractors import UNIVERSAL_PROPERTY_EXTRACTOR

logger = logging.getLogger(__name__)

class ZillowCanadaScraper(BaseScraper):
    """Zillow scraper for Canadian properties."""

    def __init__(self):
        super().__init__()
        self.use_browser = True

    @property
    def source(self):
        return DataSource.ZILLOW

    @property
    def name(self):
        return "Zillow Canada"

    @property
    def base_url(self):
        return "https://www.zillow.com"

    def build_search_url(self, address):
        # Zillow uses the same .com domain for Canadian properties
        addr_str = f"{address.street}, {address.city}, {address.state}"
        if address.postal_code:
            addr_str += f" {address.postal_code}"
        return f"{self.base_url}/homes/{quote(addr_str)}_rb/"

    async def scrape_property(self, address):
        try:
            url = self.build_search_url(address)
            logger.info(f"Zillow Canada: Scraping URL: {url}")

            data = await self.fetch_and_extract_with_browser(url, UNIVERSAL_PROPERTY_EXTRACTOR, address)

            logger.info(f"Zillow Canada: Extracted data - Price: {data.get('price')}, Beds: {data.get('bedrooms')}, Status: {data.get('status')}")

            if not data.get("price"):
                raise PropertyNotFoundError("Could not extract price")

            ptype_map = {
                "single_family": PropertyType.SINGLE_FAMILY,
                "condo": PropertyType.CONDO,
                "townhouse": PropertyType.TOWNHOUSE,
                "multi_family": PropertyType.MULTI_FAMILY,
                "land": PropertyType.LAND
            }
            status_map = {
                "for_sale": PropertyStatus.FOR_SALE,
                "sold": PropertyStatus.SOLD,
                "pending": PropertyStatus.PENDING,
                "for_rent": PropertyStatus.FOR_RENT,
                "off_market": PropertyStatus.OFF_MARKET
            }

            features = PropertyFeatures(
                bedrooms=data.get("bedrooms"),
                bathrooms=data.get("bathrooms"),
                square_feet=data.get("square_feet"),
                lot_size=data.get("lot_size"),
                year_built=data.get("year_built"),
                garage_spaces=data.get("garage_spaces"),
                has_pool=data.get("has_pool", False),
                has_fireplace=data.get("has_fireplace", False),
                has_ac=data.get("has_ac", False),
                has_basement=data.get("has_basement", False),
                stories=data.get("stories")
            )

            price = float(data["price"])
            price_per_sqft = round(price / features.square_feet, 2) if features.square_feet and features.square_feet > 0 else None

            images = []
            for idx, img_url in enumerate(data.get("image_urls", [])[:20]):
                if img_url.startswith("//"):
                    img_url = "https:" + img_url
                elif img_url.startswith("/"):
                    img_url = self.base_url + img_url
                images.append(ImageMetadata(url=img_url, is_primary=(idx == 0), order=idx))

            prop = Property(
                address=address,
                property_type=ptype_map.get(data.get("property_type", "single_family"), PropertyType.SINGLE_FAMILY),
                status=status_map.get(data.get("status", "for_sale"), PropertyStatus.FOR_SALE),
                features=features,
                financials=PropertyFinancials(
                    price=price,
                    currency=Currency.CAD,  # Canadian currency
                    price_per_sqft=price_per_sqft
                ),
                details=PropertyDetails(
                    description=data.get("description"),
                    mls_id=data.get("mls_id")
                ),
                images=images,
                data_source=self.source,
                source_url=url,
                last_scraped=datetime.now(timezone.utc)
            )

            self.log_scrape_result(address, True)
            return prop

        except PropertyNotFoundError:
            self.log_scrape_result(address, False, "Property not found")
            raise
        except Exception as e:
            self.log_scrape_result(address, False, str(e))
            raise PropertyNotFoundError(str(e))
