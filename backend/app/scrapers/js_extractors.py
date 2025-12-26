"""Reusable JavaScript extraction scripts for property scrapers."""

# Universal property extraction script that works for most real estate sites
UNIVERSAL_PROPERTY_EXTRACTOR = """
() => {
    const getText = (selector) => {
        const el = document.querySelector(selector);
        return el ? el.innerText.trim() : null;
    };

    const getNumber = (text) => {
        if (!text) return null;
        const cleaned = text.replace(/[^0-9.]/g, '');
        return cleaned ? parseFloat(cleaned) : null;
    };

    // Check if this is a search results page or listing page
    const bodyText = document.body.innerText;
    const lowerText = bodyText.toLowerCase();

    // If we see multiple prices or "results" text, this is likely a search results page
    const allPrices = bodyText.match(/\\$([\\d,]+(?:\\.\\d{2})?)/g);
    const isSearchResults = (allPrices && allPrices.length > 3) ||
                           lowerText.includes('search results') ||
                           lowerText.includes('listings found') ||
                           lowerText.includes('properties found');

    if (isSearchResults) {
        // We're on a search results page - try to find and click the first relevant listing
        console.log('Detected search results page, looking for first listing...');

        // Look for listing links
        const listingLinks = Array.from(document.querySelectorAll('a[href*="/"]'))
            .filter(a => {
                const href = a.href;
                return (href.includes('listing') ||
                       href.includes('property') ||
                       href.includes('home') ||
                       href.includes('address') ||
                       href.match(/\\/\\d+/)) &&
                       !href.includes('search') &&
                       !href.includes('map');
            });

        if (listingLinks.length > 0) {
            // Return indication that we need to navigate to actual listing
            return {
                is_search_results: true,
                listing_url: listingLinks[0].href,
                error: 'Search results page - need to navigate to actual listing'
            };
        }
    }

    // Extract price - prioritize larger numbers
    let price = null;
    const priceMatches = bodyText.match(/\\$([\\d,]+(?:\\.\\d{2})?)/g);
    if (priceMatches) {
        const prices = priceMatches.map(p => getNumber(p)).filter(p => p && p > 10000);
        price = Math.max(...prices);
    }

    // Extract bedrooms - look for "X bed" or "X bedroom" but avoid "2-car" etc
    let bedrooms = null;
    const bedroomMatches = bodyText.match(/(\\d+)\\s*(?:bed(?:room)?s?)(?!\\s*car|\\s*garage)/gi);
    if (bedroomMatches && bedroomMatches.length > 0) {
        // Take the most common number
        const counts = bedroomMatches.map(m => parseInt(m.match(/\\d+/)[0]));
        bedrooms = Math.max(...counts);
    }

    // Extract bathrooms
    let bathrooms = null;
    const bathroomMatch = bodyText.match(/(\\d+(?:\\.\\d+)?)\\s*(?:bath(?:room)?s?)/i);
    if (bathroomMatch) {
        bathrooms = parseFloat(bathroomMatch[1]);
    }

    // Extract square feet - prefer larger numbers
    let squareFeet = null;
    const sqftMatches = bodyText.match(/([\\d,]+)\\s*(?:sq\\.?\\s*ft|sqft|square\\s*feet)/gi);
    if (sqftMatches) {
        const sqfts = sqftMatches.map(s => getNumber(s)).filter(s => s && s > 100);
        if (sqfts.length > 0) {
            squareFeet = Math.max(...sqfts);
        }
    }

    // Extract lot size
    let lotSize = null;
    const lotMatch = bodyText.match(/([\\d,]+(?:\\.\\d+)?)\\s*(?:acre|ac\\b)/i);
    if (lotMatch) {
        lotSize = parseFloat(lotMatch[1]);
    }

    // Extract year built
    let yearBuilt = null;
    const yearMatch = bodyText.match(/(?:built|year)\\s*:?\\s*(19\\d{2}|20\\d{2})/i);
    if (yearMatch) {
        yearBuilt = parseInt(yearMatch[1]);
    }

    // Extract garage spaces
    let garageSpaces = null;
    const garageMatch = bodyText.match(/(\\d+)\\s*(?:car\\s*garage|garage\\s*spaces?)/i);
    if (garageMatch) {
        garageSpaces = parseInt(garageMatch[1]);
    }

    // Extract MLS ID
    let mlsId = null;
    const mlsMatch = bodyText.match(/MLS\\s*#?\\s*:?\\s*([A-Z0-9]+)/i);
    if (mlsMatch) {
        mlsId = mlsMatch[1];
    }

    // Get description - find longest paragraph
    let description = null;
    const paragraphs = Array.from(document.querySelectorAll('p, div[class*="description"], div[class*="details"], div[class*="about"]'));
    let maxLength = 0;
    for (const p of paragraphs) {
        const text = p.innerText.trim();
        if (text.length > maxLength && text.length > 200 && !text.includes('Cloudflare') && !text.includes('cookie')) {
            description = text;
            maxLength = text.length;
        }
    }

    // Features from text
    const hasPool = lowerText.includes('pool');
    const hasFireplace = lowerText.includes('fireplace');
    const hasAC = lowerText.includes('air conditioning') || lowerText.includes('central air') || lowerText.includes(' ac ');
    const hasBasement = lowerText.includes('basement');

    // Extract stories
    let stories = null;
    const storyMatch = bodyText.match(/(\\d+)\\s*(?:story|storey|stor|level)(?!\\s*building)/i);
    if (storyMatch) {
        stories = parseInt(storyMatch[1]);
    }

    // Property type
    let propertyType = 'single_family';
    if (lowerText.includes('condo') || lowerText.includes('apartment')) {
        propertyType = 'condo';
    } else if (lowerText.includes('townhouse') || lowerText.includes('townhome')) {
        propertyType = 'townhouse';
    } else if (lowerText.includes('multi') || lowerText.includes('duplex') || lowerText.includes('triplex')) {
        propertyType = 'multi_family';
    } else if (lowerText.includes('land') || lowerText.includes('lot')) {
        propertyType = 'land';
    }

    // Status
    let status = 'for_sale';
    if (lowerText.includes('sold')) {
        status = 'sold';
    } else if (lowerText.includes('pending')) {
        status = 'pending';
    } else if (lowerText.includes('for rent') || lowerText.includes('for lease')) {
        status = 'for_rent';
    }

    // Get images - filter out logos and small images
    const images = Array.from(document.querySelectorAll('img'))
        .map(img => img.src || img.getAttribute('data-src'))
        .filter(src => src && 
            !src.includes('logo') && 
            !src.includes('icon') && 
            (src.includes('cloudinary') || src.includes('realtor') || src.includes('zillow') || 
             src.includes('redfin') || src.includes('zolo') || src.includes('housesigma')))
        .slice(0, 20);

    return {
        price: price,
        bedrooms: bedrooms,
        bathrooms: bathrooms,
        square_feet: squareFeet,
        lot_size: lotSize,
        year_built: yearBuilt,
        garage_spaces: garageSpaces,
        property_type: propertyType,
        status: status,
        description: description,
        mls_id: mlsId,
        has_pool: hasPool,
        has_fireplace: hasFireplace,
        has_ac: hasAC,
        has_basement: hasBasement,
        stories: stories,
        image_urls: images
    };
}
"""
