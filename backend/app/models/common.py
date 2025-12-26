"""Common models and enums used across the application."""

from enum import Enum
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class PropertyStatus(str, Enum):
    """Property listing status."""
    FOR_SALE = "for_sale"
    SOLD = "sold"
    PENDING = "pending"
    OFF_MARKET = "off_market"
    FOR_RENT = "for_rent"
    RENTED = "rented"


class PropertyType(str, Enum):
    """Property type classification."""
    SINGLE_FAMILY = "single_family"
    CONDO = "condo"
    TOWNHOUSE = "townhouse"
    MULTI_FAMILY = "multi_family"
    LAND = "land"
    COMMERCIAL = "commercial"
    OTHER = "other"


class Country(str, Enum):
    """Supported countries."""
    US = "US"
    CANADA = "CA"


class Currency(str, Enum):
    """Supported currencies."""
    USD = "USD"
    CAD = "CAD"


class DataSource(str, Enum):
    """Data source for property information."""
    ZILLOW = "zillow"
    REDFIN = "redfin"
    REALTOR_COM = "realtor_com"
    REALTOR_CA = "realtor_ca"
    HOUSESIGMA = "housesigma"
    ZOLO = "zolo"
    MANUAL = "manual"


class Address(BaseModel):
    """Structured address model."""
    street: str = Field(..., description="Street address")
    unit: Optional[str] = Field(None, description="Unit/Suite/Apt number")
    city: str = Field(..., description="City name")
    state: str = Field(..., description="State/Province code")
    postal_code: str = Field(..., description="Postal/ZIP code")
    country: Country = Field(..., description="Country code")

    @property
    def full_address(self) -> str:
        """Return formatted full address."""
        country_str = self.country.value if isinstance(self.country, Enum) else self.country
        if self.unit:
            return f"{self.unit} - {self.street}, {self.city}, {self.state} {self.postal_code}, {country_str}"
        return f"{self.street}, {self.city}, {self.state} {self.postal_code}, {country_str}"

    @property
    def street_without_unit(self) -> str:
        """Return street address without unit number."""
        return self.street

    class Config:
        use_enum_values = True


class Location(BaseModel):
    """Geographic coordinates."""
    latitude: float = Field(..., ge=-90, le=90, description="Latitude coordinate")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude coordinate")


class ImageMetadata(BaseModel):
    """Image metadata and analysis."""
    url: str = Field(..., description="Image URL")
    caption: Optional[str] = Field(None, description="Image caption")
    room_type: Optional[str] = Field(None, description="Room type (bedroom, kitchen, etc.)")
    analysis: Optional[str] = Field(None, description="AI-generated image analysis")
    is_primary: bool = Field(False, description="Primary listing image")
    order: int = Field(0, description="Display order")


class PriceHistory(BaseModel):
    """Historical price data point."""
    date: datetime = Field(..., description="Date of price change")
    price: float = Field(..., gt=0, description="Price in local currency")
    event: str = Field(..., description="Event type (listed, price_change, sold)")
    source: Optional[DataSource] = Field(None, description="Data source")

    class Config:
        use_enum_values = True


class TaxInfo(BaseModel):
    """Property tax information."""
    annual_amount: Optional[float] = Field(None, gt=0, description="Annual tax amount")
    year: Optional[int] = Field(None, description="Tax year")
    assessment_value: Optional[float] = Field(None, gt=0, description="Assessed value")


class HOAInfo(BaseModel):
    """Homeowners Association information."""
    fee: Optional[float] = Field(None, ge=0, description="HOA fee amount")
    frequency: Optional[str] = Field(None, description="Payment frequency (monthly, annually)")
    amenities: list[str] = Field(default_factory=list, description="HOA amenities")


class SchoolInfo(BaseModel):
    """School district information."""
    name: str = Field(..., description="School name")
    type: str = Field(..., description="School type (elementary, middle, high)")
    rating: Optional[float] = Field(None, ge=0, le=10, description="School rating")
    distance: Optional[float] = Field(None, ge=0, description="Distance in miles/km")
    district: Optional[str] = Field(None, description="School district name")


class MarketStats(BaseModel):
    """Market statistics for an area."""
    median_price: Optional[float] = Field(None, gt=0, description="Median sale price")
    avg_price_per_sqft: Optional[float] = Field(None, gt=0, description="Average price per sqft")
    days_on_market: Optional[int] = Field(None, ge=0, description="Average days on market")
    inventory_count: Optional[int] = Field(None, ge=0, description="Number of active listings")
    price_trend: Optional[float] = Field(None, description="Price trend percentage")
    last_updated: Optional[datetime] = Field(None, description="Last update timestamp")


class BaseDocument(BaseModel):
    """Base model for all documents with common fields."""
    id: Optional[str] = Field(None, description="Unique identifier")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
        use_enum_values = True
