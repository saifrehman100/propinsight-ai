"""User request/response schemas."""

from typing import Optional, Any
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field

from app.models.user import User, UserPreferences, SavedSearch
from app.models.common import Country


class UserCreateRequest(BaseModel):
    """Request schema for user creation."""
    firebase_uid: str = Field(..., description="Firebase authentication UID")
    email: EmailStr = Field(..., description="User email address")
    display_name: Optional[str] = Field(None, description="Display name")
    photo_url: Optional[str] = Field(None, description="Profile photo URL")

    class Config:
        json_schema_extra = {
            "example": {
                "firebase_uid": "firebase_abc123",
                "email": "user@example.com",
                "display_name": "John Doe",
                "photo_url": "https://example.com/photo.jpg"
            }
        }


class UserUpdateRequest(BaseModel):
    """Request schema for user update."""
    display_name: Optional[str] = Field(None, description="Display name")
    photo_url: Optional[str] = Field(None, description="Profile photo URL")
    preferences: Optional[UserPreferences] = Field(None, description="User preferences")

    class Config:
        json_schema_extra = {
            "example": {
                "display_name": "John Doe",
                "preferences": {
                    "preferred_currency": "USD",
                    "preferred_country": "US",
                    "notification_email": True
                }
            }
        }


class UserResponse(BaseModel):
    """Response schema for user data."""
    user: User

    class Config:
        json_schema_extra = {
            "example": {
                "user": {
                    "id": "user_123",
                    "email": "user@example.com",
                    "display_name": "John Doe",
                    "firebase_uid": "firebase_abc123",
                    "preferences": {
                        "preferred_currency": "USD",
                        "preferred_country": "US"
                    }
                }
            }
        }


class UserPreferencesUpdateRequest(BaseModel):
    """Request schema for updating user preferences."""
    preferred_currency: Optional[str] = Field(None, description="Preferred currency")
    preferred_country: Optional[Country] = Field(None, description="Preferred country")
    price_range_min: Optional[float] = Field(None, ge=0, description="Minimum price")
    price_range_max: Optional[float] = Field(None, ge=0, description="Maximum price")
    property_types: Optional[list[str]] = Field(None, description="Preferred property types")
    notification_email: Optional[bool] = Field(None, description="Email notifications")
    notification_price_drops: Optional[bool] = Field(None, description="Price drop notifications")
    notification_new_listings: Optional[bool] = Field(None, description="New listing notifications")

    class Config:
        use_enum_values = True
        json_schema_extra = {
            "example": {
                "preferred_currency": "USD",
                "preferred_country": "US",
                "price_range_min": 300000,
                "price_range_max": 800000,
                "notification_price_drops": True
            }
        }


class SavedSearchRequest(BaseModel):
    """Request schema for creating a saved search."""
    name: str = Field(..., description="Search name", min_length=1, max_length=100)
    location: str = Field(..., description="Search location", min_length=1)
    min_price: Optional[float] = Field(None, ge=0, description="Minimum price")
    max_price: Optional[float] = Field(None, ge=0, description="Maximum price")
    property_types: list[str] = Field(default_factory=list, description="Property types")
    min_bedrooms: Optional[int] = Field(None, ge=0, description="Minimum bedrooms")
    min_bathrooms: Optional[float] = Field(None, ge=0, description="Minimum bathrooms")
    min_sqft: Optional[int] = Field(None, ge=0, description="Minimum square feet")
    notify_on_new: bool = Field(False, description="Notify on new matches")

    class Config:
        json_schema_extra = {
            "example": {
                "name": "SF Condos",
                "location": "San Francisco, CA",
                "min_price": 500000,
                "max_price": 1000000,
                "property_types": ["condo"],
                "min_bedrooms": 2,
                "notify_on_new": True
            }
        }


class SavedSearchResponse(BaseModel):
    """Response schema for saved search."""
    search: SavedSearch

    class Config:
        json_schema_extra = {
            "example": {
                "search": {
                    "id": "search_123",
                    "name": "SF Condos",
                    "location": "San Francisco, CA",
                    "min_price": 500000,
                    "max_price": 1000000,
                    "notify_on_new": True
                }
            }
        }


class SavedSearchListResponse(BaseModel):
    """Response schema for saved search list."""
    searches: list[SavedSearch] = Field(..., description="List of saved searches")
    total: int = Field(..., ge=0, description="Total count")


class FavoriteToggleRequest(BaseModel):
    """Request schema for toggling favorite status."""
    property_id: str = Field(..., description="Property ID")
    is_favorite: bool = Field(True, description="Favorite status (defaults to True)")
    notes: Optional[str] = Field(None, description="Optional notes")

    class Config:
        json_schema_extra = {
            "example": {
                "property_id": "prop_123",
                "is_favorite": True
            }
        }


class AddRecentPropertyRequest(BaseModel):
    """Request schema for adding a recent property."""
    property_id: str = Field(..., description="Property ID")
    address: Optional[str] = Field(None, description="Property address")
    country: Optional[str] = Field(None, description="Country")

    class Config:
        json_schema_extra = {
            "example": {
                "property_id": "prop_123",
                "address": "123 Main St, City, State",
                "country": "US"
            }
        }


class SavedPropertyItem(BaseModel):
    """Schema for a saved property item."""
    id: str = Field(..., description="Saved property ID (property_id)")
    userId: str = Field(..., description="User ID")
    propertyId: str = Field(..., description="Property ID")
    property: Any = Field(..., description="Full property details")
    savedAt: str = Field(..., description="Timestamp when saved")
    notes: Optional[str] = Field(None, description="User notes")


class FavoriteListResponse(BaseModel):
    """Response schema for favorite properties list."""
    savedProperties: list[SavedPropertyItem] = Field(..., description="List of saved properties with details")
    total: int = Field(..., ge=0, description="Total count")


class SearchHistoryItem(BaseModel):
    """Schema for a search history item."""
    id: str = Field(..., description="Search history ID")
    address: str = Field(..., description="Search address")
    country: str = Field(..., description="Country")
    timestamp: str = Field(..., description="Search timestamp")
    propertyId: Optional[str] = Field(None, description="Property ID if found")


class RecentPropertiesResponse(BaseModel):
    """Response schema for recently viewed properties."""
    searchHistory: list[SearchHistoryItem] = Field(..., description="List of recent searches")
    total: int = Field(..., ge=0, description="Total count")


class UserStatsResponse(BaseModel):
    """Response schema for user statistics."""
    total_searches: int = Field(..., ge=0, description="Total searches")
    total_chats: int = Field(..., ge=0, description="Total chat messages")
    favorite_count: int = Field(..., ge=0, description="Favorite properties count")
    saved_searches_count: int = Field(..., ge=0, description="Saved searches count")
    recent_properties_count: int = Field(..., ge=0, description="Recent properties count")

    class Config:
        json_schema_extra = {
            "example": {
                "total_searches": 42,
                "total_chats": 128,
                "favorite_count": 5,
                "saved_searches_count": 3,
                "recent_properties_count": 10
            }
        }
