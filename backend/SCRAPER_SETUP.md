# Web Scraper Setup Guide

## Overview
This application uses Playwright-based web scrapers to fetch property data from various real estate websites for both US and Canadian markets.

## Quick Setup

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Install Playwright Browsers
**This is the most common issue for US scrapers not working!**

```bash
# Install Chromium browser for Playwright
playwright install chromium

# Install system dependencies (may require sudo on Linux)
playwright install-deps
```

### 3. Verify Installation
```bash
playwright --version
```

## Supported Sources

### US Scrapers
- **Zillow** (Primary) - Uses browser automation
- **Redfin** (Fallback) - Uses browser automation
- **Realtor.com** (Fallback) - Uses browser automation

### Canada Scrapers
- **Realtor.ca** (Primary) - Uses browser automation
- **HouseSigma** (Fallback) - Uses browser automation
- **Zolo** (Fallback) - Uses browser automation

## Common Issues

### Issue 1: "Playwright executable doesn't exist"
**Cause:** Playwright browsers not installed
**Fix:**
```bash
playwright install chromium
```

### Issue 2: US Properties Not Found
**Causes:**
1. Playwright browsers not installed (see above)
2. Anti-bot protection (Cloudflare, PerimeterX)
3. Invalid address format

**Debug Steps:**
```bash
# 1. Check if Playwright is installed
playwright --version

# 2. Test with a known valid address
# Example: "1600 Amphitheatre Parkway, Mountain View, CA 94043"

# 3. Check backend logs for specific errors
tail -f logs/app.log
```

### Issue 3: Cloudflare/Anti-Bot Blocking
**Symptoms:** Scrapers timeout or return empty data
**Mitigation:** The scrapers include stealth features:
- Realistic browser fingerprints
- Random user agents
- Proper headers
- Wait for Cloudflare challenges

If still blocked, try:
- Increase timeout in `backend/app/config/settings.py`
- Use a different IP/VPN
- Add delays between requests

### Issue 4: Canadian Properties Work but US Don't
**Likely Cause:** Playwright browsers not properly installed
**Fix:** Run the setup script
```bash
./setup_scrapers.sh
```

## Testing Scrapers

### Test Individual Scraper
```python
import asyncio
from app.models.common import Address, Country
from app.scrapers.us.zillow import ZillowScraper

async def test_zillow():
    address = Address(
        street="1600 Amphitheatre Parkway",
        city="Mountain View",
        state="CA",
        postal_code="94043",
        country=Country.US
    )

    async with ZillowScraper() as scraper:
        property_data = await scraper.scrape_property(address)
        print(property_data)

asyncio.run(test_zillow())
```

### Test via API
```bash
curl -X POST http://localhost:8000/api/v1/properties/search \
  -H "Content-Type: application/json" \
  -d '{
    "address": "1600 Amphitheatre Parkway, Mountain View, CA 94043",
    "country": "US"
  }'
```

## Environment Variables

Required in `.env`:
```bash
# Scraper Settings
SCRAPER_TIMEOUT=60
SCRAPER_MAX_RETRIES=3
USER_AGENT="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"

# Optional: Proxy settings if needed
# HTTP_PROXY=http://proxy:port
# HTTPS_PROXY=https://proxy:port
```

## Fallback Mechanism

The scraper factory implements automatic fallback:
1. Tries primary source (Zillow for US, Realtor.ca for Canada)
2. If fails, tries secondary source (Redfin)
3. If fails, tries tertiary source (Realtor.com)
4. Returns error only if all sources fail

## Monitoring

Check logs for scraper status:
```bash
# View real-time logs
tail -f logs/app.log | grep -i "scraper\|zillow\|redfin"

# Check for errors
grep -i "error\|failed" logs/app.log | tail -20
```

## Performance Optimization

### Caching
Properties are cached in Redis for 1 hour to reduce scraping load:
- Cache key: `property:{address_hash}`
- TTL: 3600 seconds
- Invalidated on property update

### Rate Limiting
Built-in rate limiting to avoid being blocked:
- Max 1 request per 2 seconds per source
- Max 30 requests per minute per IP
- Exponential backoff on errors

## Troubleshooting Checklist

- [ ] Python 3.11+ installed
- [ ] Virtual environment activated
- [ ] Requirements installed (`pip install -r requirements.txt`)
- [ ] Playwright browsers installed (`playwright install chromium`)
- [ ] `.env` file configured
- [ ] Redis running (for caching)
- [ ] Firebase credentials configured (for storage)
- [ ] Port 8000 available for backend

## Getting Help

If scrapers still fail after following this guide:
1. Check backend logs for specific error messages
2. Verify the address format matches examples
3. Test with known valid addresses
4. Check if the target website structure has changed
5. Try manually visiting the scraper URL to see if it loads
