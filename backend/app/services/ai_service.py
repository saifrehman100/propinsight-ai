"""AI service for chat and analysis using Gemini."""

import logging
from typing import List, Dict, Optional
from app.models.property import Property, PropertyAnalysis
from app.models.chat import ChatMessage, Conversation
from app.llm.gemini_client import gemini_client
from app.llm.prompts import SystemPrompts, PromptTemplates
from app.services.property_service import property_service

logger = logging.getLogger(__name__)


class AIService:
    """Service for AI-powered features using Gemini."""

    async def chat(
        self,
        message: str,
        conversation: Conversation,
        property_id: Optional[str] = None,
        include_context: bool = True
    ) -> str:
        """
        Generate chat response.

        Args:
            message: User message
            conversation: Conversation object
            property_id: Optional property ID for context
            include_context: Whether to include property context

        Returns:
            AI response text
        """
        try:
            # Get property context if provided
            property_context = None
            if property_id and include_context:
                property_obj = await property_service.get_property(property_id)
                if property_obj:
                    property_context = property_obj

            # Build messages for chat
            messages = []

            # Convert conversation history to message format
            for msg in conversation.get_recent_messages(limit=10):
                messages.append({
                    'role': msg.role,
                    'content': msg.content
                })

            # Add current message
            if property_context:
                # Include property context in message
                context_str = PromptTemplates.property_context(property_context)
                full_message = f"Property Context:\n{context_str}\n\nUser Question: {message}"
            else:
                full_message = message

            messages.append({
                'role': 'user',
                'content': full_message
            })

            # Generate response
            response = await gemini_client.generate_chat_response(
                messages=messages,
                system_instruction=SystemPrompts.CHAT_ASSISTANT,
                temperature=0.7
            )

            logger.info(f"Generated chat response for conversation {conversation.id}")
            return response

        except Exception as e:
            logger.error(f"Error generating chat response: {e}")
            return "I apologize, but I'm having trouble generating a response right now. Please try again."

    async def analyze_property(
        self,
        property: Property,
        include_comparables: bool = False
    ) -> PropertyAnalysis:
        """
        Generate comprehensive property analysis.

        Args:
            property: Property to analyze
            include_comparables: Whether to include comparable analysis

        Returns:
            PropertyAnalysis object
        """
        try:
            # Build analysis prompt
            prompt = PromptTemplates.analysis_prompt(property, include_comparables)

            # Generate analysis
            response = await gemini_client.generate_text(
                prompt=prompt,
                temperature=0.4,
                max_tokens=2048
            )

            # Parse response into structured analysis
            analysis = self._parse_analysis_response(response, property.id)

            logger.info(f"Generated analysis for property {property.id}")
            return analysis

        except Exception as e:
            logger.error(f"Error analyzing property: {e}")
            raise

    def _parse_analysis_response(
        self,
        response: str,
        property_id: str
    ) -> PropertyAnalysis:
        """Parse AI response into PropertyAnalysis object."""
        # Extract sections from response
        sections = {}
        current_section = None
        current_content = []

        for line in response.split('\n'):
            line = line.strip()
            if line.startswith('**') and line.endswith('**'):
                # Save previous section
                if current_section:
                    sections[current_section] = '\n'.join(current_content).strip()
                # Start new section
                current_section = line.strip('*').lower()
                current_content = []
            elif line.startswith('- '):
                current_content.append(line[2:])
            elif line:
                current_content.append(line)

        # Save last section
        if current_section:
            sections[current_section] = '\n'.join(current_content).strip()

        # Extract structured data
        summary = sections.get('summary', 'Analysis generated')

        # Extract strengths (list items)
        strengths = []
        if 'strengths' in sections:
            for line in sections['strengths'].split('\n'):
                if line.strip():
                    strengths.append(line.strip())

        # Extract weaknesses
        weaknesses = []
        if 'weaknesses' in sections:
            for line in sections['weaknesses'].split('\n'):
                if line.strip():
                    weaknesses.append(line.strip())

        market_position = sections.get('market position', 'Market analysis pending')
        investment_potential = sections.get('investment potential', 'Investment analysis pending')

        return PropertyAnalysis(
            property_id=property_id,
            summary=summary,
            strengths=strengths[:5],  # Top 5
            weaknesses=weaknesses[:5],  # Top 5
            market_position=market_position,
            investment_potential=investment_potential,
            confidence_score=0.8  # Default confidence
        )

    async def generate_suggestions(
        self,
        conversation: Conversation,
        property_id: Optional[str] = None
    ) -> List[str]:
        """
        Generate suggested questions for user.

        Args:
            conversation: Current conversation
            property_id: Optional property context

        Returns:
            List of suggested questions
        """
        try:
            # Get property context
            context_str = "general real estate questions"
            if property_id:
                property_obj = await property_service.get_property(property_id)
                if property_obj:
                    context_str = f"property at {property_obj.address.full_address}"

            # Default suggestions based on context
            if property_id:
                return [
                    "What are the property taxes for this home?",
                    "Tell me about the neighborhood and schools",
                    "How does this price compare to similar properties?",
                    "What are the estimated monthly costs?",
                    "Is this a good investment opportunity?"
                ]
            else:
                return [
                    "Help me find properties in my budget",
                    "What should I look for when buying a home?",
                    "Explain the home buying process",
                    "How do I calculate affordability?",
                    "What are the current market conditions?"
                ]

        except Exception as e:
            logger.error(f"Error generating suggestions: {e}")
            return []

    async def summarize_conversation(self, conversation: Conversation) -> str:
        """
        Generate a summary of the conversation.

        Args:
            conversation: Conversation to summarize

        Returns:
            Summary text
        """
        try:
            if not conversation.messages:
                return "New conversation"

            # Get recent messages
            messages = conversation.get_recent_messages(limit=20)
            conversation_text = "\n".join([
                f"{msg.role}: {msg.content}"
                for msg in messages
            ])

            prompt = f"""Summarize this real estate conversation in 1-2 sentences:

{conversation_text}

Summary:"""

            summary = await gemini_client.generate_text(
                prompt=prompt,
                temperature=0.3,
                max_tokens=100,
                model_type='flash'  # Use fast model for summaries
            )

            return summary.strip()

        except Exception as e:
            logger.error(f"Error summarizing conversation: {e}")
            return "Real estate discussion"


# Global instance
ai_service = AIService()
