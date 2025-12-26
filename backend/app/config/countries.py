from typing import Dict, List, Any


SUPPORTED_COUNTRIES: Dict[str, Dict[str, Any]] = {
    "US": {
        "name": "United States",
        "flag": "🇺🇸",
        "currency": "USD",
        "currency_symbol": "$",
        "sources": ["zillow", "redfin", "realtor_com"],
        "primary_source": "zillow",
        "address_format": "{street}, {city}, {state} {zip}",
        "default_mortgage_rate": 6.5,
        "default_property_tax_rate": 1.1,
        "default_down_payment": 20,
        "states": [
            "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA",
            "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD",
            "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ",
            "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI", "SC",
            "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY"
        ]
    },
    "CA": {
        "name": "Canada",
        "flag": "🇨🇦",
        "currency": "CAD",
        "currency_symbol": "$",
        "sources": ["realtor_ca", "housesigma", "zolo"],
        "primary_source": "realtor_ca",
        "address_format": "{street}, {city}, {province} {postal}",
        "default_mortgage_rate": 5.5,
        "default_property_tax_rate": 0.9,
        "default_down_payment": 20,
        "provinces": [
            "AB", "BC", "MB", "NB", "NL", "NT", "NS", "NU",
            "ON", "PE", "QC", "SK", "YT"
        ]
    }
}


def get_country_config(country_code: str) -> Dict[str, Any]:
    """Get configuration for a specific country."""
    if country_code not in SUPPORTED_COUNTRIES:
        raise ValueError(f"Unsupported country: {country_code}")
    return SUPPORTED_COUNTRIES[country_code]


def is_supported_country(country_code: str) -> bool:
    """Check if a country code is supported."""
    return country_code in SUPPORTED_COUNTRIES
