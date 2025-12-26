"""Address parsing utilities."""

import logging
import re
from typing import Optional
from app.models.common import Address, Country

logger = logging.getLogger(__name__)


class AddressParser:
    """Parser for address strings."""

    # US state abbreviations
    US_STATES = {
        'AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'FL', 'GA',
        'HI', 'ID', 'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD',
        'MA', 'MI', 'MN', 'MS', 'MO', 'MT', 'NE', 'NV', 'NH', 'NJ',
        'NM', 'NY', 'NC', 'ND', 'OH', 'OK', 'OR', 'PA', 'RI', 'SC',
        'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV', 'WI', 'WY'
    }

    # Canadian provinces
    CA_PROVINCES = {
        'AB', 'BC', 'MB', 'NB', 'NL', 'NS', 'NT', 'NU', 'ON', 'PE', 'QC', 'SK', 'YT'
    }

    @staticmethod
    def parse(address_string: str, country: Optional[Country] = None) -> Optional[Address]:
        """Parse address string into Address object."""
        try:
            address_string = address_string.strip()

            # Split by commas
            parts = [p.strip() for p in address_string.split(',')]

            if len(parts) < 3:
                logger.warning(f"Address has insufficient parts: {address_string}")
                return None

            street_part = parts[0]
            city = parts[1]

            # Extract unit number if present (e.g., "701 - 1011 Deta Road" or "#701 - 1011 Deta Road")
            unit = None
            street = street_part

            # Pattern 1: "701 - 1011 Deta Road" or "#701 - 1011 Deta Road"
            unit_match = re.match(r'^#?(\d+)\s*[-–]\s*(.+)$', street_part)
            if unit_match:
                unit = unit_match.group(1)
                street = unit_match.group(2).strip()
            else:
                # Pattern 2: "Unit 701, 1011 Deta Road" or "Apt 701, 1011 Deta Road"
                unit_match = re.match(r'^(?:Unit|Apt|Suite|#)\s*(\d+)[,\s]+(.+)$', street_part, re.IGNORECASE)
                if unit_match:
                    unit = unit_match.group(1)
                    street = unit_match.group(2).strip()

            # Last part should have state/province and postal code
            last_part = parts[-1]

            # Try to detect country if not provided
            if country is None:
                country = AddressParser._detect_country(last_part)

            # Extract state and postal code
            state, postal_code = AddressParser._parse_state_and_postal(last_part, country)

            if not state or not postal_code:
                logger.warning(f"Could not parse state/postal from: {last_part}")
                return None

            return Address(
                street=street,
                unit=unit,
                city=city,
                state=state,
                postal_code=postal_code,
                country=country
            )

        except Exception as e:
            logger.error(f"Error parsing address: {e}")
            return None

    @staticmethod
    def _detect_country(location_part: str) -> Country:
        """Detect country from location string."""
        location_upper = location_part.upper()

        # Check for Canadian postal code pattern (A1A 1A1)
        if re.search(r'[A-Z]\d[A-Z]\s*\d[A-Z]\d', location_upper):
            return Country.CANADA

        # Check for US ZIP code pattern
        if re.search(r'\d{5}(-\d{4})?', location_part):
            # Look for state abbreviation
            for state in AddressParser.US_STATES:
                if state in location_upper.split():
                    return Country.US

        # Check for Canadian province
        for province in AddressParser.CA_PROVINCES:
            if province in location_upper.split():
                return Country.CANADA

        # Default to US
        return Country.US

    @staticmethod
    def _parse_state_and_postal(
        location_part: str,
        country: Country
    ) -> tuple[Optional[str], Optional[str]]:
        """Extract state/province and postal code."""
        parts = location_part.strip().split()

        state = None
        postal_code = None

        if country == Country.US:
            # US: State ZIP
            for part in parts:
                part_upper = part.upper()
                if part_upper in AddressParser.US_STATES:
                    state = part_upper
                elif re.match(r'^\d{5}(-\d{4})?$', part):
                    postal_code = part

        elif country == Country.CANADA:
            # Canada: Province A1A 1A1
            for part in parts:
                part_upper = part.upper()
                if part_upper in AddressParser.CA_PROVINCES:
                    state = part_upper

            # Extract Canadian postal code
            postal_match = re.search(r'[A-Z]\d[A-Z]\s*\d[A-Z]\d', location_part.upper())
            if postal_match:
                postal_code = postal_match.group().replace(' ', '')

        return state, postal_code


address_parser = AddressParser()
