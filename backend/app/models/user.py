"""User data models."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, EmailStr

from .common import BaseDocument, Country


class UserPreferences(BaseModel):
    """User preferences and settings."""
    preferred_currency: str = Field("USD", description="Preferred currency")
    preferred_country: Country = Field(Country.US, description="Preferred country")
    price_range_min: Optional[float] = Field(None, ge=0, description="Minimum price filter")
    price_range_max: Optional[float] = Field(None, ge=0, description="Maximum price filter")
    property_types: list[str] = Field(default_factory=list, description="Preferred property types")
    notification_email: bool = Field(True, description="Email notifications enabled")
    notification_price_drops: bool = Field(True, description="Price drop notifications")
    notification_new_listings: bool = Field(False, description="New listing notifications")

    class Config:
        use_enum_values = True


class SavedSearch(BaseModel):
    """Saved property search criteria."""
    id: Optional[str] = Field(None, description="Search ID")
    name: str = Field(..., description="Search name")
    location: str = Field(..., description="Search location")
    min_price: Optional[float] = Field(None, ge=0, description="Minimum price")
    max_price: Optional[float] = Field(None, ge=0, description="Maximum price")
    property_types: list[str] = Field(default_factory=list, description="Property types")
    min_bedrooms: Optional[int] = Field(None, ge=0, description="Minimum bedrooms")
    min_bathrooms: Optional[float] = Field(None, ge=0, description="Minimum bathrooms")
    min_sqft: Optional[int] = Field(None, ge=0, description="Minimum square feet")
    notify_on_new: bool = Field(False, description="Notify on new matches")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class User(BaseDocument):
    """User model."""
    # Basic Info
    email: EmailStr = Field(..., description="User email address")
    display_name: Optional[str] = Field(None, description="Display name")
    photo_url: Optional[str] = Field(None, description="Profile photo URL")

    # Firebase Auth
    firebase_uid: str = Field(..., description="Firebase authentication UID")
    email_verified: bool = Field(False, description="Email verification status")

    # Preferences
    preferences: UserPreferences = Field(
        default_factory=UserPreferences,
        description="User preferences"
    )

    # Saved Data
    favorite_property_ids: list[str] = Field(
        default_factory=list,
        description="Favorited property IDs"
    )
    saved_searches: list[SavedSearch] = Field(
        default_factory=list,
        description="Saved searches"
    )
    recent_property_ids: list[str] = Field(
        default_factory=list,
        description="Recently viewed property IDs"
    )

    # Usage Stats
    total_searches: int = Field(0, ge=0, description="Total number of searches")
    total_chats: int = Field(0, ge=0, description="Total chat messages")
    last_active: Optional[datetime] = Field(None, description="Last activity timestamp")

    # Subscription (for future use)
    subscription_tier: str = Field("free", description="Subscription tier")
    subscription_expires: Optional[datetime] = Field(None, description="Subscription expiration")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

    def add_favorite(self, property_id: str) -> None:
        """Add property to favorites."""
        if property_id not in self.favorite_property_ids:
            self.favorite_property_ids.append(property_id)
            self.updated_at = datetime.utcnow()

    def remove_favorite(self, property_id: str) -> None:
        """Remove property from favorites."""
        if property_id in self.favorite_property_ids:
            self.favorite_property_ids.remove(property_id)
            self.updated_at = datetime.utcnow()

    def add_recent_property(self, property_id: str, max_recent: int = 20) -> None:
        """Add property to recently viewed, maintaining max limit."""
        if property_id in self.recent_property_ids:
            self.recent_property_ids.remove(property_id)
        self.recent_property_ids.insert(0, property_id)
        self.recent_property_ids = self.recent_property_ids[:max_recent]
        self.updated_at = datetime.utcnow()

    def is_favorite(self, property_id: str) -> bool:
        """Check if property is favorited."""
        return property_id in self.favorite_property_ids
