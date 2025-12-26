#!/usr/bin/env python
"""Test script to debug property scraping."""

import asyncio
import logging
import sys
from app.models.common import Address, Country
from app.scrapers.us.zillow import ZillowScraper
from app.scrapers.us.redfin import RedfinScraper
from app.scrapers.us.realtor_com import RealtorComScraper

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


async def test_scraper(scraper_class, address):
    """Test a specific scraper with an address."""
    scraper_name = scraper_class.__name__
    print(f"\n{'='*60}")
    print(f"Testing {scraper_name}")
    print(f"{'='*60}\n")

    try:
        async with scraper_class() as scraper:
            url = scraper.build_search_url(address)
            print(f"Search URL: {url}\n")

            property_data = await scraper.scrape_property(address)

            print(f"✅ SUCCESS - {scraper_name}")
            print(f"Price: ${property_data.financials.price:,.2f}")
            print(f"Bedrooms: {property_data.features.bedrooms}")
            print(f"Bathrooms: {property_data.features.bathrooms}")
            print(f"Square Feet: {property_data.features.square_feet:,}")
            print(f"Type: {property_data.property_type}")
            print(f"Status: {property_data.status}")

            return True

    except Exception as e:
        print(f"❌ FAILED - {scraper_name}")
        print(f"Error: {str(e)}\n")
        return False


async def main():
    """Main test function."""

    # Test address (you can change this)
    if len(sys.argv) > 1:
        address_str = sys.argv[1]
        parts = address_str.split(',')
        if len(parts) >= 3:
            street = parts[0].strip()
            city = parts[1].strip()
            state_zip = parts[2].strip().split()
            state = state_zip[0] if len(state_zip) > 0 else "NY"
            postal = state_zip[1] if len(state_zip) > 1 else ""
        else:
            print("Invalid address format. Use: 'Street, City, State ZIP'")
            return
    else:
        # Default test address from user's logs
        street = "3626 Bay View Ave"
        city = "Brooklyn"
        state = "NY"
        postal = "11224"

    address = Address(
        street=street,
        city=city,
        state=state,
        postal_code=postal,
        country=Country.US
    )

    print("="*60)
    print("PROPERTY SCRAPER TEST")
    print("="*60)
    print(f"\nTesting Address: {address.full_address}\n")

    scrapers = [
        ZillowScraper,
        RedfinScraper,
        RealtorComScraper
    ]

    results = []
    for scraper_class in scrapers:
        success = await test_scraper(scraper_class, address)
        results.append((scraper_class.__name__, success))

    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60 + "\n")

    for scraper_name, success in results:
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"{scraper_name:20s} - {status}")

    passed = sum(1 for _, success in results if success)
    print(f"\n{passed}/{len(results)} scrapers succeeded")

    if passed == 0:
        print("\n⚠️  All scrapers failed!")
        print("\nPossible issues:")
        print("1. Property doesn't exist or is off-market")
        print("2. Address format is incorrect")
        print("3. Playwright browsers not installed (run: playwright install chromium)")
        print("4. GEMINI_API_KEY not set in .env (required for AI fallback)")
        print("5. Anti-bot protection blocking requests")
        print("\nTry a known valid address:")
        print("  python test_property.py '1600 Amphitheatre Parkway, Mountain View, CA 94043'")


if __name__ == "__main__":
    asyncio.run(main())
