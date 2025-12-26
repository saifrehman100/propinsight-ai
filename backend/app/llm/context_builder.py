"""Context builder for AI prompts."""

import logging
from typing import List, Dict, Any, Optional
from app.models.property import Property
from app.models.chat import Conversation

logger = logging.getLogger(__name__)


class ContextBuilder:
    """Builder for constructing AI context from various sources."""

    @staticmethod
    def _get_value(field):
        """Get enum value or string."""
        return field.value if hasattr(field, 'value') else field

    @staticmethod
    def build_property_context(property: Property) -> str:
        """Build detailed property context string."""
        lines = [
            f"Property: {property.address.full_address}",
            f"Type: {ContextBuilder._get_value(property.property_type)}",
            f"Status: {ContextBuilder._get_value(property.status)}",
            f"Price: {ContextBuilder._get_value(property.financials.currency)} {property.financials.price:,.0f}",
        ]

        if property.features.bedrooms:
            lines.append(f"Bedrooms: {property.features.bedrooms}")
        if property.features.bathrooms:
            lines.append(f"Bathrooms: {property.features.bathrooms}")
        if property.features.square_feet:
            lines.append(f"Size: {property.features.square_feet:,} sqft")

        return "\n".join(lines)

    @staticmethod
    def build_conversation_context(
        conversation: Conversation,
        max_messages: int = 10
    ) -> List[Dict[str, str]]:
        """Build conversation history context."""
        messages = conversation.get_recent_messages(max_messages)
        return [
            {'role': msg.role, 'content': msg.content}
            for msg in messages
        ]

    @staticmethod
    def build_multi_property_context(properties: List[Property]) -> str:
        """Build context for multiple properties."""
        if not properties:
            return "No properties available."

        lines = [f"Comparing {len(properties)} properties:\n"]

        for i, prop in enumerate(properties, 1):
            lines.append(f"\nProperty {i}:")
            lines.append(f"  Address: {prop.address.full_address}")
            lines.append(f"  Price: {ContextBuilder._get_value(prop.financials.currency)} {prop.financials.price:,.0f}")
            if prop.features.bedrooms:
                lines.append(f"  Beds: {prop.features.bedrooms}")
            if prop.features.bathrooms:
                lines.append(f"  Baths: {prop.features.bathrooms}")

        return "\n".join(lines)


context_builder = ContextBuilder()
