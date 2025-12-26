"""Debug version of property extractor with detailed logging."""

DEBUG_PROPERTY_EXTRACTOR = """
() => {
    console.log('[DEBUG] Starting property extraction...');

    const getText = (selector) => {
        const el = document.querySelector(selector);
        return el ? el.innerText.trim() : null;
    };

    const getNumber = (text) => {
        if (!text) return null;
        const cleaned = text.replace(/[^0-9.]/g, '');
        return cleaned ? parseFloat(cleaned) : null;
    };

    const bodyText = document.body.innerText;
    const lowerText = bodyText.toLowerCase();

    console.log('[DEBUG] Page title:', document.title);
    console.log('[DEBUG] Body text length:', bodyText.length);
    console.log('[DEBUG] First 500 chars:', bodyText.substring(0, 500));

    // Extract price - prioritize larger numbers
    let price = null;
    const priceMatches = bodyText.match(/\\$([\\d,]+(?:\\.\\d{2})?)/g);
    console.log('[DEBUG] Price matches found:', priceMatches ? priceMatches.length : 0);
    if (priceMatches) {
        console.log('[DEBUG] Price matches:', priceMatches.slice(0, 10));
        const prices = priceMatches.map(p => getNumber(p)).filter(p => p && p > 10000);
        console.log('[DEBUG] Filtered prices (>10k):', prices.slice(0, 10));
        price = prices.length > 0 ? Math.max(...prices) : null;
    }
    console.log('[DEBUG] Final price:', price);

    // Extract bedrooms
    let bedrooms = null;
    const bedroomMatches = bodyText.match(/(\\d+)\\s*(?:bed(?:room)?s?)(?!\\s*car|\\s*garage)/gi);
    console.log('[DEBUG] Bedroom matches:', bedroomMatches ? bedroomMatches.slice(0, 5) : null);
    if (bedroomMatches && bedroomMatches.length > 0) {
        const counts = bedroomMatches.map(m => parseInt(m.match(/\\d+/)[0]));
        bedrooms = Math.max(...counts);
    }
    console.log('[DEBUG] Bedrooms:', bedrooms);

    // Extract bathrooms
    let bathrooms = null;
    const bathroomMatch = bodyText.match(/(\\d+(?:\\.\\d+)?)\\s*(?:bath(?:room)?s?)/i);
    console.log('[DEBUG] Bathroom match:', bathroomMatch);
    if (bathroomMatch) {
        bathrooms = parseFloat(bathroomMatch[1]);
    }
    console.log('[DEBUG] Bathrooms:', bathrooms);

    // Extract square feet
    let squareFeet = null;
    const sqftMatches = bodyText.match(/([\\d,]+)\\s*(?:sq\\.?\\s*ft|sqft|square\\s*feet)/gi);
    console.log('[DEBUG] SqFt matches:', sqftMatches ? sqftMatches.slice(0, 5) : null);
    if (sqftMatches) {
        const sqfts = sqftMatches.map(s => getNumber(s)).filter(s => s && s > 100);
        console.log('[DEBUG] Filtered sqft:', sqfts.slice(0, 5));
        if (sqfts.length > 0) {
            squareFeet = Math.max(...sqfts);
        }
    }
    console.log('[DEBUG] Square feet:', squareFeet);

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

    // Get description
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

    // Features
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

    // Get images
    const images = Array.from(document.querySelectorAll('img'))
        .map(img => img.src || img.getAttribute('data-src'))
        .filter(src => src &&
            !src.includes('logo') &&
            !src.includes('icon') &&
            (src.includes('cloudinary') || src.includes('realtor') || src.includes('zillow') ||
             src.includes('redfin') || src.includes('zolo') || src.includes('housesigma')))
        .slice(0, 20);

    const result = {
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

    console.log('[DEBUG] Extraction result:', result);
    return result;
}
"""
