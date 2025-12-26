"""Property request/response schemas."""

from typing import Optional
from pydantic import BaseModel, Field

from app.models.common import PropertyStatus, PropertyType, Country
from app.models.property import Property, PropertyAnalysis, PropertyComparable
from app.schemas.serializers import FlatPropertyResponse, FlatComparableResponse


class PropertySearchRequest(BaseModel):
    """Request schema for property search."""
    address: str = Field(..., description="Property address to search", min_length=3)
    country: Optional[Country] = Field(Country.US, description="Country code")

    class Config:
        use_enum_values = True
        json_schema_extra = {
            "example": {
                "address": "123 Main St, San Francisco, CA 94102",
                "country": "US"
            }
        }


class PropertyFilterRequest(BaseModel):
    """Request schema for filtering properties."""
    city: Optional[str] = Field(None, description="City name")
    state: Optional[str] = Field(None, description="State/Province code")
    country: Optional[Country] = Field(None, description="Country code")
    min_price: Optional[float] = Field(None, ge=0, description="Minimum price")
    max_price: Optional[float] = Field(None, ge=0, description="Maximum price")
    min_bedrooms: Optional[int] = Field(None, ge=0, description="Minimum bedrooms")
    max_bedrooms: Optional[int] = Field(None, ge=0, description="Maximum bedrooms")
    min_bathrooms: Optional[float] = Field(None, ge=0, description="Minimum bathrooms")
    max_bathrooms: Optional[float] = Field(None, ge=0, description="Maximum bathrooms")
    min_sqft: Optional[int] = Field(None, gt=0, description="Minimum square feet")
    max_sqft: Optional[int] = Field(None, gt=0, description="Maximum square feet")
    property_types: Optional[list[PropertyType]] = Field(None, description="Property types")
    status: Optional[list[PropertyStatus]] = Field(None, description="Property statuses")
    limit: int = Field(20, ge=1, le=100, description="Results limit")
    offset: int = Field(0, ge=0, description="Results offset")

    class Config:
        use_enum_values = True


class PropertyResponse(BaseModel):
    """Response schema for property data."""
    property: FlatPropertyResponse
    analysis: Optional[PropertyAnalysis] = Field(None, description="AI-generated analysis")

    class Config:
        json_schema_extra = {
            "example": {
                "property": {
                    "id": "prop_123",
                    "address": "123 Main St",
                    "city": "San Francisco",
                    "state": "CA",
                    "zipCode": "94102",
                    "country": "US",
                    "propertyType": "Single Family",
                    "status": "For Sale",
                    "price": 1500000,
                    "bedrooms": 3,
                    "bathrooms": 2.5,
                    "squareFeet": 2000
                }
            }
        }


class PropertyListResponse(BaseModel):
    """Response schema for property list."""
    properties: list[Property] = Field(..., description="List of properties")
    total: int = Field(..., ge=0, description="Total count")
    limit: int = Field(..., ge=1, description="Results limit")
    offset: int = Field(..., ge=0, description="Results offset")


class PropertyAnalysisRequest(BaseModel):
    """Request schema for property analysis."""
    property_id: str = Field(..., description="Property ID to analyze")
    include_comparables: bool = Field(True, description="Include comparable properties")
    comparable_count: int = Field(5, ge=1, le=20, description="Number of comparables")
    radius_miles: float = Field(1.0, ge=0.1, le=10, description="Search radius in miles")


class PropertyAnalysisResponse(BaseModel):
    """Response schema for property analysis."""
    analysis: PropertyAnalysis

    class Config:
        json_schema_extra = {
            "example": {
                "analysis": {
                    "property_id": "prop_123",
                    "summary": "Excellent property in desirable location...",
                    "strengths": ["Great location", "Recently renovated"],
                    "weaknesses": ["Small lot size"],
                    "market_position": "Priced competitively...",
                    "investment_potential": "Strong appreciation potential...",
                    "confidence_score": 0.85
                }
            }
        }


class ComparablesRequest(BaseModel):
    """Request schema for finding comparable properties."""
    property_id: str = Field(..., description="Property ID")
    count: int = Field(5, ge=1, le=20, description="Number of comparables")
    radius_miles: float = Field(1.0, ge=0.1, le=10, description="Search radius in miles")
    max_price_diff_pct: float = Field(20.0, ge=0, le=100, description="Max price difference %")


class ComparablesResponse(BaseModel):
    """Response schema for comparable properties."""
    property_id: str = Field(..., description="Subject property ID")
    comparables: list[PropertyComparable] = Field(..., description="Comparable properties")
    search_radius: float = Field(..., description="Search radius used")


class PropertyUpdateRequest(BaseModel):
    """Request schema for updating property data."""
    user_notes: Optional[str] = Field(None, description="User notes")
    is_favorite: Optional[bool] = Field(None, description="Favorite status")

    class Config:
        json_schema_extra = {
            "example": {
                "user_notes": "Great potential, needs inspection",
                "is_favorite": True
            }
        }


class PropertyImageAnalysisRequest(BaseModel):
    """Request schema for image analysis."""
    image_url: str = Field(..., description="Image URL to analyze")
    property_id: Optional[str] = Field(None, description="Associated property ID")


class PropertyImageAnalysisResponse(BaseModel):
    """Response schema for image analysis."""
    analysis: str = Field(..., description="AI-generated image analysis")
    room_type: Optional[str] = Field(None, description="Detected room type")
    features: list[str] = Field(default_factory=list, description="Detected features")
    condition_score: Optional[float] = Field(None, ge=0, le=10, description="Condition score")
