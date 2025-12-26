"""Models package."""

from app.models.common import (
    PropertyStatus,
    PropertyType,
    Country,
    Currency,
    DataSource,
    Address,
    Location,
    ImageMetadata,
    PriceHistory,
    TaxInfo,
    HOAInfo,
    SchoolInfo,
    MarketStats,
    BaseDocument
)
from app.models.property import (
    PropertyFeatures,
    PropertyFinancials,
    PropertyDetails,
    Property,
    PropertyComparable,
    PropertyAnalysis
)
from app.models.user import (
    UserPreferences,
    SavedSearch,
    User
)
from app.models.chat import (
    MessageRole,
    ChatMessage,
    ConversationContext,
    Conversation,
    ChatFeedback
)

__all__ = [
    # Common
    'PropertyStatus',
    'PropertyType',
    'Country',
    'Currency',
    'DataSource',
    'Address',
    'Location',
    'ImageMetadata',
    'PriceHistory',
    'TaxInfo',
    'HOAInfo',
    'SchoolInfo',
    'MarketStats',
    'BaseDocument',
    # Property
    'PropertyFeatures',
    'PropertyFinancials',
    'PropertyDetails',
    'Property',
    'PropertyComparable',
    'PropertyAnalysis',
    # User
    'UserPreferences',
    'SavedSearch',
    'User',
    # Chat
    'MessageRole',
    'ChatMessage',
    'ConversationContext',
    'Conversation',
    'ChatFeedback'
]