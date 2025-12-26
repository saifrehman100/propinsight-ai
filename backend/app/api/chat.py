"""Chat API endpoints."""

import logging
from fastapi import APIRouter, HTTPException
from app.schemas.chat import (
    ChatMessageRequest,
    ChatMessageResponse,
    ConversationListResponse,
    ConversationResponse,
    ConversationCreateRequest,
    ConversationUpdateRequest,
    ChatFeedbackRequest,
    ChatSuggestionsResponse
)
from app.models.chat import Conversation, MessageRole
from app.services.ai_service import ai_service
from app.db.firebase_client import firebase_client

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/message", response_model=ChatMessageResponse)
async def send_message(request: ChatMessageRequest):
    """Send a chat message and get AI response."""
    try:
        # Get or create conversation
        if request.conversation_id:
            conversation = firebase_client.get_conversation(request.conversation_id)
            if not conversation:
                raise HTTPException(status_code=404, detail="Conversation not found")
        else:
            # Create new conversation
            conversation = Conversation(user_id="default_user")  # TODO: Get from auth
            conv_id = firebase_client.create_conversation(conversation)
            conversation.id = conv_id

        # Add user message
        conversation.add_message(
            role=MessageRole.USER,
            content=request.message,
            property_ids=[request.property_id] if request.property_id else []
        )

        # Set active property if provided
        if request.property_id:
            conversation.set_active_property(request.property_id)

        # Generate AI response
        response_text = await ai_service.chat(
            message=request.message,
            conversation=conversation,
            property_id=request.property_id,
            include_context=request.include_property_context
        )

        # Add assistant message
        assistant_msg = conversation.add_message(
            role=MessageRole.ASSISTANT,
            content=response_text
        )

        # Update conversation in database
        firebase_client.update_conversation(
            conversation.id,
            {
                'messages': [msg.dict() for msg in conversation.messages],
                'context': conversation.context.dict(),
                'message_count': conversation.message_count,
                'last_message_at': conversation.last_message_at
            }
        )

        return ChatMessageResponse(
            conversation_id=conversation.id,
            message=assistant_msg,
            context_used=request.include_property_context,
            property_ids=conversation.context.property_ids
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing chat message: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/conversations", response_model=ConversationResponse)
async def create_conversation(request: ConversationCreateRequest):
    """Create a new conversation."""
    try:
        conversation = Conversation(
            user_id="default_user",  # TODO: Get from auth
            title=request.title
        )

        if request.property_id:
            conversation.set_active_property(request.property_id)

        conv_id = firebase_client.create_conversation(conversation)
        conversation.id = conv_id

        return ConversationResponse(conversation=conversation)

    except Exception as e:
        logger.error(f"Error creating conversation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/conversations/property/{property_id}", response_model=ConversationListResponse)
async def list_conversations(property_id: str, limit: int = 20, offset: int = 0):
    """List conversations for a property."""
    try:
        conversations = firebase_client.get_user_conversations(
            property_id=property_id,
            limit=limit,
            offset=offset
        )

        return ConversationListResponse(
            conversations=conversations,
            total=len(conversations),
            limit=limit,
            offset=offset
        )

    except Exception as e:
        logger.error(f"Error listing conversations: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/conversations/{property_id}", response_model=ConversationResponse)
async def get_conversation_by_property(property_id: str):
    """Get all messages for a property (merges all conversations)."""
    try:
        # Get all conversations for this property
        conversations = firebase_client.get_user_conversations(
            property_id=property_id,
            limit=100,  # Get all conversations
            offset=0
        )

        if not conversations:
            # Return empty conversation
            raise HTTPException(status_code=404, detail="No conversation found for this property")

        # Merge all messages from all conversations
        all_messages = []
        earliest_created = conversations[0].created_at if conversations else None
        latest_updated = conversations[0].updated_at if conversations else None

        for conv in conversations:
            all_messages.extend(conv.messages)
            if conv.created_at and (not earliest_created or conv.created_at < earliest_created):
                earliest_created = conv.created_at
            if conv.updated_at and (not latest_updated or conv.updated_at > latest_updated):
                latest_updated = conv.updated_at

        # Sort messages by timestamp
        all_messages.sort(key=lambda m: m.timestamp)

        # Create a merged conversation
        merged_conversation = Conversation(
            id=conversations[0].id,  # Use the most recent conversation ID
            user_id=conversations[0].user_id,
            created_at=earliest_created,
            updated_at=latest_updated,
            messages=all_messages,
            context=conversations[0].context,
            is_active=True,
            last_message_at=all_messages[-1].timestamp if all_messages else latest_updated,
            message_count=len(all_messages)
        )

        return ConversationResponse(conversation=merged_conversation)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting conversation for property {property_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/conversations/{conversation_id}", response_model=ConversationResponse)
async def update_conversation(conversation_id: str, request: ConversationUpdateRequest):
    """Update a conversation."""
    try:
        updates = {}
        if request.title is not None:
            updates['title'] = request.title
        if request.is_active is not None:
            updates['is_active'] = request.is_active

        success = firebase_client.update_conversation(conversation_id, updates)
        if not success:
            raise HTTPException(status_code=404, detail="Conversation not found")

        conversation = firebase_client.get_conversation(conversation_id)
        return ConversationResponse(conversation=conversation)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating conversation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str):
    """Delete a conversation."""
    try:
        success = firebase_client.delete_conversation(conversation_id)
        if not success:
            raise HTTPException(status_code=404, detail="Conversation not found")

        return {"message": "Conversation deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting conversation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/suggestions", response_model=ChatSuggestionsResponse)
async def get_suggestions(conversation_id: str = None, property_id: str = None):
    """Get suggested questions for user."""
    try:
        conversation = None
        if conversation_id:
            conversation = firebase_client.get_conversation(conversation_id)

        suggestions = await ai_service.generate_suggestions(
            conversation or Conversation(user_id="default"),
            property_id=property_id
        )

        return ChatSuggestionsResponse(
            suggestions=suggestions,
            context="property_details" if property_id else "general"
        )

    except Exception as e:
        logger.error(f"Error generating suggestions: {e}")
        raise HTTPException(status_code=500, detail=str(e))
