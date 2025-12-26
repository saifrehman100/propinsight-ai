"""General calculation utilities."""

import logging
from typing import Optional
from datetime import datetime

logger = logging.getLogger(__name__)


def calculate_age(year_built: int) -> int:
    """Calculate property age."""
    return datetime.now().year - year_built


def calculate_lot_size_sqft(acres: float) -> int:
    """Convert acres to square feet."""
    return int(acres * 43560)


def calculate_distance(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float
) -> float:
    """Calculate distance between two coordinates in miles."""
    from math import radians, sin, cos, sqrt, atan2

    R = 3959  # Earth's radius in miles

    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))

    return round(R * c, 2)


def calculate_price_change_pct(old_price: float, new_price: float) -> float:
    """Calculate percentage price change."""
    if old_price == 0:
        return 0.0
    return round(((new_price - old_price) / old_price) * 100, 2)
