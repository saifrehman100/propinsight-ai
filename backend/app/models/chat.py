"""Chat and conversation models."""

from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel, Field

from .common import BaseDocument


class MessageRole(str):
    """Message role types."""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class ChatMessage(BaseModel):
    """Individual chat message."""
    id: Optional[str] = Field(None, description="Message ID")
    role: str = Field(..., description="Message role (user/assistant/system)")
    content: str = Field(..., description="Message content")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Message timestamp")

    # Optional metadata
    property_ids: list[str] = Field(default_factory=list, description="Referenced property IDs")
    images: list[str] = Field(default_factory=list, description="Image URLs in message")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Additional metadata")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ConversationContext(BaseModel):
    """Context for a conversation."""
    # Current focus
    active_property_id: Optional[str] = Field(None, description="Currently discussed property")
    property_ids: list[str] = Field(default_factory=list, description="All referenced properties")

    # User intent
    user_intent: Optional[str] = Field(None, description="Detected user intent")
    search_criteria: dict[str, Any] = Field(default_factory=dict, description="Active search criteria")

    # Location context
    location: Optional[str] = Field(None, description="Current location context")

    # Preferences from conversation
    extracted_preferences: dict[str, Any] = Field(
        default_factory=dict,
        description="Preferences extracted from conversation"
    )


class Conversation(BaseDocument):
    """Complete conversation/chat session."""
    # Ownership
    user_id: str = Field(..., description="User ID")

    # Conversation metadata
    title: Optional[str] = Field(None, description="Conversation title")
    messages: list[ChatMessage] = Field(default_factory=list, description="Chat messages")
    context: ConversationContext = Field(
        default_factory=ConversationContext,
        description="Conversation context"
    )

    # Status
    is_active: bool = Field(True, description="Conversation is active")
    last_message_at: Optional[datetime] = Field(None, description="Last message timestamp")

    # Analytics
    message_count: int = Field(0, ge=0, description="Total message count")
    property_count: int = Field(0, ge=0, description="Unique properties discussed")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

    def add_message(self, role: str, content: str, **kwargs) -> ChatMessage:
        """Add a message to the conversation."""
        # Generate ID if not provided
        import uuid
        if 'id' not in kwargs or not kwargs['id']:
            kwargs['id'] = str(uuid.uuid4())

        message = ChatMessage(role=role, content=content, **kwargs)
        self.messages.append(message)
        self.message_count = len(self.messages)
        self.last_message_at = message.timestamp
        self.updated_at = datetime.utcnow()

        # Update property tracking
        if kwargs.get('property_ids'):
            for prop_id in kwargs['property_ids']:
                if prop_id not in self.context.property_ids:
                    self.context.property_ids.append(prop_id)
            self.property_count = len(self.context.property_ids)

        return message

    def get_recent_messages(self, limit: int = 10) -> list[ChatMessage]:
        """Get recent messages."""
        return self.messages[-limit:] if self.messages else []

    def set_active_property(self, property_id: str) -> None:
        """Set the currently active property."""
        self.context.active_property_id = property_id
        if property_id not in self.context.property_ids:
            self.context.property_ids.append(property_id)
            self.property_count = len(self.context.property_ids)
        self.updated_at = datetime.utcnow()

    def auto_generate_title(self) -> str:
        """Auto-generate conversation title from first user message."""
        if not self.messages:
            return "New Conversation"

        first_user_msg = next(
            (msg for msg in self.messages if msg.role == MessageRole.USER),
            None
        )

        if first_user_msg:
            # Take first 50 chars of first user message
            title = first_user_msg.content[:50]
            if len(first_user_msg.content) > 50:
                title += "..."
            return title

        return "New Conversation"


class ChatFeedback(BaseModel):
    """User feedback on a chat response."""
    conversation_id: str = Field(..., description="Conversation ID")
    message_index: int = Field(..., ge=0, description="Message index in conversation")
    rating: int = Field(..., ge=1, le=5, description="Rating (1-5)")
    feedback_text: Optional[str] = Field(None, description="Optional feedback text")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Feedback timestamp")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
