"""Serializers for transforming backend models to frontend-compatible formats."""

from typing import Optional, List
from pydantic import BaseModel, Field

from app.models.property import Property, PropertyComparable
from app.models.common import PropertyStatus, ImageMetadata, PriceHistory


class FlatPropertyResponse(BaseModel):
    """Flattened property response matching frontend expectations."""

    # IDs and metadata
    id: str

    # Address fields (flattened)
    address: str  # Full street address
    city: str
    state: str
    zipCode: str
    country: str

    # Financial fields (flattened)
    price: float
    pricePerSquareFoot: Optional[float] = None

    # Feature fields (flattened)
    bedrooms: Optional[int] = None
    bathrooms: Optional[float] = None
    squareFeet: Optional[int] = None
    propertyType: str
    yearBuilt: Optional[int] = None
    lotSize: Optional[float] = None

    # Description and details
    description: Optional[str] = None

    # Images
    images: List[str] = Field(default_factory=list)

    # Location
    latitude: Optional[float] = None
    longitude: Optional[float] = None

    # Status
    status: str  # "For Sale", "Sold", etc.
    listingDate: Optional[str] = None

    # Additional info
    features: List[str] = Field(default_factory=list)
    priceHistory: List[dict] = Field(default_factory=list)
    comparables: List[dict] = Field(default_factory=list)
    marketValue: Optional[float] = None
    daysOnMarket: Optional[int] = None

    @classmethod
    def from_property(cls, prop: Property) -> "FlatPropertyResponse":
        """Convert a Property model to flattened response."""

        # Convert status enum to frontend format
        status_map = {
            "for_sale": "For Sale",
            "sold": "Sold",
            "pending": "Pending",
            "for_rent": "For Rent",
            "off_market": "Off Market",
        }

        # Convert property type enum to frontend format
        type_map = {
            "single_family": "Single Family",
            "condo": "Condo",
            "townhouse": "Townhouse",
            "multi_family": "Multi Family",
            "land": "Land",
            "commercial": "Commercial",
            "other": "Other"
        }

        # Extract image URLs and filter out invalid/app store images
        image_urls = []
        if prop.images:
            for img in prop.images:
                url = img.url if hasattr(img, 'url') else img
                # Filter out app store icons, logos, and other non-property images
                if url and isinstance(url, str):
                    if not any(x in url.lower() for x in ['appstore', 'google-play', 'app-store', 'play-store', 'logo', 'icon']):
                        image_urls.append(url)

        # Build feature list
        features = []
        if prop.features:
            if prop.features.has_pool:
                features.append("Pool")
            if prop.features.has_fireplace:
                features.append("Fireplace")
            if prop.features.has_ac:
                features.append("Air Conditioning")
            if prop.features.has_basement:
                features.append("Basement")
            if prop.features.garage_spaces and prop.features.garage_spaces > 0:
                features.append(f"{prop.features.garage_spaces}-Car Garage")

        # Convert price history
        price_history = []
        if prop.price_history:
            for ph in prop.price_history:
                price_history.append({
                    "date": ph.date.isoformat() if hasattr(ph.date, 'isoformat') else str(ph.date),
                    "price": ph.price,
                    "event": ph.event
                })

        return cls(
            id=prop.id or "",
            address=prop.address.street if prop.address else "",
            city=prop.address.city if prop.address else "",
            state=prop.address.state if prop.address else "",
            zipCode=prop.address.postal_code if prop.address else "",
            country=prop.address.country if prop.address else "US",
            price=prop.financials.price if prop.financials else 0,
            pricePerSquareFoot=prop.financials.price_per_sqft if prop.financials else None,
            bedrooms=prop.features.bedrooms if prop.features else None,
            bathrooms=prop.features.bathrooms if prop.features else None,
            squareFeet=prop.features.square_feet if prop.features else None,
            propertyType=type_map.get(str(prop.property_type).lower(), str(prop.property_type)),
            yearBuilt=prop.features.year_built if prop.features else None,
            lotSize=prop.features.lot_size if prop.features else None,
            description=prop.details.description if prop.details else None,
            images=image_urls,
            latitude=prop.location.latitude if prop.location else None,
            longitude=prop.location.longitude if prop.location else None,
            status=status_map.get(str(prop.status).lower(), str(prop.status)),
            listingDate=prop.created_at.isoformat() if prop.created_at else None,
            features=features,
            priceHistory=price_history,
            comparables=[],  # Will be populated separately
            marketValue=None,  # Can be populated from analysis
            daysOnMarket=prop.details.days_on_market if prop.details else None,
        )


class FlatComparableResponse(BaseModel):
    """Flattened comparable property response."""
    id: str
    address: str
    price: float
    bedrooms: Optional[int]
    bathrooms: Optional[float]
    squareFeet: Optional[int]
    distance: float
    soldDate: Optional[str] = None
    similarity: float
    image: Optional[str] = None

    @classmethod
    def from_comparable(cls, comp: PropertyComparable) -> "FlatComparableResponse":
        """Convert a PropertyComparable to flattened response."""
        prop = comp.property
        return cls(
            id=prop.id or "",
            address=f"{prop.address.street}, {prop.address.city}, {prop.address.state}" if prop.address else "",
            price=prop.financials.price if prop.financials else 0,
            bedrooms=prop.features.bedrooms if prop.features else None,
            bathrooms=prop.features.bathrooms if prop.features else None,
            squareFeet=prop.features.square_feet if prop.features else None,
            distance=comp.distance,
            soldDate=None,  # Can be extracted from price_history if available
            similarity=comp.similarity_score,
            image=prop.images[0].url if prop.images else None
        )
