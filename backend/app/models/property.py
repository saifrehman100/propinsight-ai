"""Property data models."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

from .common import (
    BaseDocument,
    Address,
    Location,
    PropertyStatus,
    PropertyType,
    DataSource,
    Currency,
    ImageMetadata,
    PriceHistory,
    TaxInfo,
    HOAInfo,
    SchoolInfo,
)


class PropertyFeatures(BaseModel):
    """Detailed property features and amenities."""
    bedrooms: Optional[int] = Field(None, ge=0, description="Number of bedrooms")
    bathrooms: Optional[float] = Field(None, ge=0, description="Number of bathrooms")
    square_feet: Optional[int] = Field(None, gt=0, description="Interior square footage")
    lot_size: Optional[float] = Field(None, gt=0, description="Lot size in acres")
    year_built: Optional[int] = Field(None, ge=1800, le=2100, description="Year built")
    stories: Optional[int] = Field(None, ge=1, description="Number of stories")
    garage_spaces: Optional[int] = Field(None, ge=0, description="Number of garage spaces")
    parking_spaces: Optional[int] = Field(None, ge=0, description="Total parking spaces")
    has_pool: bool = Field(False, description="Has swimming pool")
    has_fireplace: bool = Field(False, description="Has fireplace")
    has_ac: bool = Field(False, description="Has air conditioning")
    has_heating: bool = Field(False, description="Has heating system")
    has_basement: bool = Field(False, description="Has basement")
    heating_type: Optional[str] = Field(None, description="Heating system type")
    cooling_type: Optional[str] = Field(None, description="Cooling system type")
    flooring_types: list[str] = Field(default_factory=list, description="Flooring materials")
    appliances: list[str] = Field(default_factory=list, description="Included appliances")
    amenities: list[str] = Field(default_factory=list, description="Property amenities")


class PropertyFinancials(BaseModel):
    """Financial details for a property."""
    price: float = Field(..., gt=0, description="Current listing price")
    currency: Currency = Field(..., description="Price currency")
    price_per_sqft: Optional[float] = Field(None, gt=0, description="Price per square foot")
    estimated_monthly_cost: Optional[float] = Field(None, ge=0, description="Estimated monthly cost")
    down_payment: Optional[float] = Field(None, ge=0, description="Down payment amount")
    mortgage_rate: Optional[float] = Field(None, ge=0, le=100, description="Mortgage interest rate")
    hoa: Optional[HOAInfo] = Field(None, description="HOA information")
    taxes: Optional[TaxInfo] = Field(None, description="Tax information")
    insurance_estimate: Optional[float] = Field(None, ge=0, description="Annual insurance estimate")

    class Config:
        use_enum_values = True


class PropertyDetails(BaseModel):
    """Additional property details."""
    description: Optional[str] = Field(None, description="Property description")
    listing_agent: Optional[str] = Field(None, description="Listing agent name")
    listing_office: Optional[str] = Field(None, description="Listing office/brokerage")
    mls_id: Optional[str] = Field(None, description="MLS listing ID")
    days_on_market: Optional[int] = Field(None, ge=0, description="Days on market")
    views: Optional[int] = Field(None, ge=0, description="Number of listing views")
    favorites: Optional[int] = Field(None, ge=0, description="Number of favorites")
    construction_type: Optional[str] = Field(None, description="Construction material type")
    roof_type: Optional[str] = Field(None, description="Roof material type")
    foundation_type: Optional[str] = Field(None, description="Foundation type")
    zoning: Optional[str] = Field(None, description="Zoning classification")
    parcel_number: Optional[str] = Field(None, description="Parcel/APN number")


class Property(BaseDocument):
    """Complete property model."""
    # Basic Info
    address: Address = Field(..., description="Property address")
    location: Optional[Location] = Field(None, description="Geographic coordinates")
    property_type: PropertyType = Field(..., description="Property type")
    status: PropertyStatus = Field(..., description="Listing status")

    # Features & Financials
    features: PropertyFeatures = Field(default_factory=PropertyFeatures, description="Property features")
    financials: PropertyFinancials = Field(..., description="Financial information")
    details: PropertyDetails = Field(default_factory=PropertyDetails, description="Additional details")

    # Media & History
    images: list[ImageMetadata] = Field(default_factory=list, description="Property images")
    price_history: list[PriceHistory] = Field(default_factory=list, description="Price history")

    # Location Data
    schools: list[SchoolInfo] = Field(default_factory=list, description="Nearby schools")
    walkability_score: Optional[int] = Field(None, ge=0, le=100, description="Walk Score")
    transit_score: Optional[int] = Field(None, ge=0, le=100, description="Transit Score")
    bike_score: Optional[int] = Field(None, ge=0, le=100, description="Bike Score")

    # Metadata
    data_source: DataSource = Field(..., description="Data source")
    source_url: Optional[str] = Field(None, description="Original listing URL")
    last_scraped: Optional[datetime] = Field(None, description="Last scraping timestamp")

    # User Data
    user_id: Optional[str] = Field(None, description="Associated user ID")
    is_favorite: bool = Field(False, description="User favorited")
    user_notes: Optional[str] = Field(None, description="User's notes")

    class Config:
        use_enum_values = True

    @property
    def primary_image(self) -> Optional[str]:
        """Get primary image URL."""
        for img in self.images:
            if img.is_primary:
                return img.url
        return self.images[0].url if self.images else None

    @property
    def bedroom_count(self) -> str:
        """Get formatted bedroom count."""
        if self.features.bedrooms is None:
            return "N/A"
        return f"{self.features.bedrooms} bd"

    @property
    def bathroom_count(self) -> str:
        """Get formatted bathroom count."""
        if self.features.bathrooms is None:
            return "N/A"
        return f"{self.features.bathrooms} ba"


class PropertyComparable(BaseModel):
    """Comparable property for analysis."""
    property: Property = Field(..., description="Comparable property data")
    distance: float = Field(..., ge=0, description="Distance from subject property (miles)")
    similarity_score: float = Field(..., ge=0, le=1, description="Similarity score (0-1)")
    comparison_notes: Optional[str] = Field(None, description="AI-generated comparison notes")


class PropertyAnalysis(BaseModel):
    """AI-generated property analysis."""
    property_id: str = Field(..., description="Property ID")
    summary: str = Field(..., description="Executive summary")
    strengths: list[str] = Field(..., description="Property strengths")
    weaknesses: list[str] = Field(..., description="Property weaknesses")
    market_position: str = Field(..., description="Market position analysis")
    investment_potential: str = Field(..., description="Investment potential")
    comparables: list[PropertyComparable] = Field(default_factory=list, description="Comparable properties")
    estimated_value_range: Optional[tuple[float, float]] = Field(None, description="Estimated value range")
    confidence_score: float = Field(..., ge=0, le=1, description="Analysis confidence (0-1)")
    generated_at: datetime = Field(default_factory=datetime.utcnow, description="Generation timestamp")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
