"""Validation utilities."""

import logging
import re
from typing import Optional

logger = logging.getLogger(__name__)


def validate_email(email: str) -> bool:
    """Validate email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_postal_code(postal_code: str, country: str) -> bool:
    """Validate postal code format."""
    if country == 'US':
        return bool(re.match(r'^\d{5}(-\d{4})?$', postal_code))
    elif country == 'CA':
        return bool(re.match(r'^[A-Z]\d[A-Z]\s*\d[A-Z]\d$', postal_code.upper()))
    return False


def validate_price(price: float) -> bool:
    """Validate price is reasonable."""
    return 0 < price < 100_000_000


def validate_coordinates(lat: float, lon: float) -> bool:
    """Validate geographic coordinates."""
    return -90 <= lat <= 90 and -180 <= lon <= 180
