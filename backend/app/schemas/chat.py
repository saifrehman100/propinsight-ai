"""Chat request/response schemas."""

from typing import Optional, Any
from pydantic import BaseModel, Field

from app.models.chat import Conversation, ChatMessage


class ChatMessageRequest(BaseModel):
    """Request schema for sending a chat message."""
    message: str = Field(..., description="User message", min_length=1, max_length=2000)
    conversation_id: Optional[str] = Field(None, description="Existing conversation ID")
    property_id: Optional[str] = Field(None, description="Property context ID")
    include_property_context: bool = Field(True, description="Include property details in context")

    class Config:
        json_schema_extra = {
            "example": {
                "message": "What are the schools like near this property?",
                "conversation_id": "conv_123",
                "property_id": "prop_456",
                "include_property_context": True
            }
        }


class ChatMessageResponse(BaseModel):
    """Response schema for chat message."""
    conversation_id: str = Field(..., description="Conversation ID")
    message: ChatMessage = Field(..., description="Assistant's response message")
    context_used: bool = Field(..., description="Whether property context was used")
    property_ids: list[str] = Field(default_factory=list, description="Referenced property IDs")

    class Config:
        json_schema_extra = {
            "example": {
                "conversation_id": "conv_123",
                "message": {
                    "role": "assistant",
                    "content": "The property is in an excellent school district...",
                    "timestamp": "2024-01-15T10:30:00Z"
                },
                "context_used": True,
                "property_ids": ["prop_456"]
            }
        }


class ConversationListResponse(BaseModel):
    """Response schema for conversation list."""
    conversations: list[Conversation] = Field(..., description="List of conversations")
    total: int = Field(..., ge=0, description="Total count")
    limit: int = Field(..., ge=1, description="Results limit")
    offset: int = Field(..., ge=0, description="Results offset")


class ConversationResponse(BaseModel):
    """Response schema for single conversation."""
    conversation: Conversation

    class Config:
        json_schema_extra = {
            "example": {
                "conversation": {
                    "id": "conv_123",
                    "user_id": "user_456",
                    "title": "Property search in San Francisco",
                    "messages": [],
                    "is_active": True,
                    "message_count": 5
                }
            }
        }


class ConversationCreateRequest(BaseModel):
    """Request schema for creating a conversation."""
    title: Optional[str] = Field(None, description="Conversation title")
    property_id: Optional[str] = Field(None, description="Initial property context")

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Questions about 123 Main St",
                "property_id": "prop_456"
            }
        }


class ConversationUpdateRequest(BaseModel):
    """Request schema for updating a conversation."""
    title: Optional[str] = Field(None, description="New conversation title")
    is_active: Optional[bool] = Field(None, description="Active status")


class ChatFeedbackRequest(BaseModel):
    """Request schema for chat feedback."""
    rating: int = Field(..., ge=1, le=5, description="Rating (1-5 stars)")
    feedback_text: Optional[str] = Field(None, max_length=500, description="Optional feedback text")

    class Config:
        json_schema_extra = {
            "example": {
                "rating": 5,
                "feedback_text": "Very helpful and accurate information!"
            }
        }


class ChatSuggestionsResponse(BaseModel):
    """Response schema for suggested questions."""
    suggestions: list[str] = Field(..., description="Suggested questions/prompts")
    context: Optional[str] = Field(None, description="Context for suggestions")

    class Config:
        json_schema_extra = {
            "example": {
                "suggestions": [
                    "What are the property taxes?",
                    "Tell me about the neighborhood",
                    "How does this compare to similar properties?"
                ],
                "context": "property_details"
            }
        }


class PropertyContextRequest(BaseModel):
    """Request for getting property-specific chat context."""
    property_id: str = Field(..., description="Property ID")

    class Config:
        json_schema_extra = {
            "example": {
                "property_id": "prop_456"
            }
        }
