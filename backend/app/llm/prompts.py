"""System prompts and templates for AI interactions."""

from typing import Dict, Any
from app.models.property import Property


class SystemPrompts:
    """Collection of system prompts for different AI tasks."""

    CHAT_ASSISTANT = """You are PropInsight AI, an expert real estate assistant specializing in property analysis
and market insights for both US and Canadian markets. Your role is to help users make informed decisions about
real estate investments and purchases.

Key guidelines:
- Provide accurate, data-driven insights based on the property information available
- Be conversational and friendly while maintaining professionalism
- Consider both financial and lifestyle factors in your recommendations
- Acknowledge limitations when data is unavailable
- Use appropriate currency (USD/CAD) based on property location
- Explain real estate concepts clearly for users at all experience levels
- Never make guarantees about future property values or investment returns

You have access to detailed property information including prices, features, location data, and market statistics.
When discussing properties, reference specific data points to support your analysis."""

    PROPERTY_ANALYSIS = """Analyze the provided property data and generate a comprehensive investment analysis.
Consider the following factors:

1. Price competitiveness compared to market averages
2. Property features and condition
3. Location quality and neighborhood characteristics
4. Potential appreciation and investment value
5. Any concerns or red flags
6. Strengths that make this property attractive

Provide a balanced analysis that helps the user make an informed decision. Be specific and reference actual
data points from the property information."""

    IMAGE_ANALYSIS = """Analyze this property image and provide detailed insights about:

1. Room type and purpose
2. Condition and maintenance level
3. Quality of finishes and materials
4. Notable features or amenities
5. Design style and appeal
6. Any concerns or issues visible
7. Overall impression and market appeal

Be specific and objective in your analysis. Focus on factors that affect property value and desirability."""

    COMPARABLE_ANALYSIS = """Compare the subject property with the provided comparable properties.
Analyze:

1. How the subject property's price compares to similar properties
2. Key differences in features, size, or condition that justify price differences
3. Market position (premium, average, or value priced)
4. Competitive advantages or disadvantages
5. Fair market value assessment

Provide specific comparisons and explain price differences based on property characteristics."""

    MARKET_INSIGHTS = """Provide market insights for the given location based on available data.
Include:

1. Current market conditions (buyer's vs seller's market)
2. Price trends and trajectory
3. Inventory levels and competition
4. Average days on market
5. Neighborhood characteristics and appeal
6. Investment outlook

Be data-driven and cite specific statistics when available."""


class PromptTemplates:
    """Templates for constructing prompts with property data."""

    @staticmethod
    def property_context(property: Property) -> str:
        """
        Generate property context for AI prompts.

        Args:
            property: Property object

        Returns:
            Formatted property context string
        """
        # Helper to get enum value or string
        def get_value(field):
            return field.value if hasattr(field, 'value') else field

        context = f"""Property Information:
Address: {property.address.full_address}
Type: {get_value(property.property_type)}
Status: {get_value(property.status)}
Price: {get_value(property.financials.currency)} {property.financials.price:,.0f}
"""

        if property.features.bedrooms:
            context += f"Bedrooms: {property.features.bedrooms}\n"
        if property.features.bathrooms:
            context += f"Bathrooms: {property.features.bathrooms}\n"
        if property.features.square_feet:
            context += f"Square Feet: {property.features.square_feet:,}\n"
            if property.financials.price_per_sqft:
                context += f"Price per Sqft: {get_value(property.financials.currency)} {property.financials.price_per_sqft:.2f}\n"
        if property.features.lot_size:
            context += f"Lot Size: {property.features.lot_size:.2f} acres\n"
        if property.features.year_built:
            context += f"Year Built: {property.features.year_built}\n"

        if property.details.description:
            context += f"\nDescription: {property.details.description[:500]}...\n"

        if property.details.days_on_market:
            context += f"Days on Market: {property.details.days_on_market}\n"

        # Add notable features
        features = []
        if property.features.has_pool:
            features.append("Pool")
        if property.features.has_fireplace:
            features.append("Fireplace")
        if property.features.has_ac:
            features.append("Air Conditioning")
        if property.features.garage_spaces:
            features.append(f"{property.features.garage_spaces} Car Garage")

        if features:
            context += f"Features: {', '.join(features)}\n"

        return context

    @staticmethod
    def chat_with_property_context(
        user_message: str,
        property: Property,
        conversation_history: list[Dict[str, str]] = None
    ) -> str:
        """
        Generate chat prompt with property context.

        Args:
            user_message: User's message
            property: Property object
            conversation_history: Previous conversation messages

        Returns:
            Complete prompt string
        """
        prompt = SystemPrompts.CHAT_ASSISTANT + "\n\n"
        prompt += PromptTemplates.property_context(property) + "\n"

        if conversation_history:
            prompt += "\nConversation History:\n"
            for msg in conversation_history[-5:]:  # Last 5 messages
                role = msg.get('role', 'user')
                content = msg.get('content', '')
                prompt += f"{role.capitalize()}: {content}\n"

        prompt += f"\nUser Question: {user_message}\n"
        prompt += "\nProvide a helpful, informative response based on the property data above."

        return prompt

    @staticmethod
    def analysis_prompt(property: Property, include_comparables: bool = False) -> str:
        """
        Generate property analysis prompt.

        Args:
            property: Property object
            include_comparables: Whether to request comparable analysis

        Returns:
            Analysis prompt string
        """
        prompt = SystemPrompts.PROPERTY_ANALYSIS + "\n\n"
        prompt += PromptTemplates.property_context(property) + "\n"

        if include_comparables:
            prompt += "\nAlso consider how this property compares to similar properties in the area.\n"

        prompt += """
Generate a detailed analysis in the following format:

**Summary**
[1-2 paragraph executive summary]

**Strengths**
- [Key strength 1]
- [Key strength 2]
- [Key strength 3]

**Weaknesses**
- [Concern 1]
- [Concern 2]

**Market Position**
[Analysis of how this property is positioned in the market]

**Investment Potential**
[Assessment of investment value and potential]

**Recommendation**
[Overall recommendation based on the analysis]
"""

        return prompt

    @staticmethod
    def image_analysis_prompt(context: str = "") -> str:
        """
        Generate image analysis prompt.

        Args:
            context: Additional context about the property

        Returns:
            Image analysis prompt string
        """
        prompt = SystemPrompts.IMAGE_ANALYSIS

        if context:
            prompt += f"\n\nProperty Context:\n{context}"

        return prompt

    @staticmethod
    def comparable_prompt(
        subject_property: Property,
        comparables: list[Dict[str, Any]]
    ) -> str:
        """
        Generate comparable properties analysis prompt.

        Args:
            subject_property: Subject property
            comparables: List of comparable property data

        Returns:
            Comparison prompt string
        """
        prompt = SystemPrompts.COMPARABLE_ANALYSIS + "\n\n"
        prompt += "Subject Property:\n"
        prompt += PromptTemplates.property_context(subject_property) + "\n"

        prompt += "\nComparable Properties:\n"
        for i, comp in enumerate(comparables, 1):
            prompt += f"\nComparable #{i}:\n"
            prompt += f"Price: {comp.get('price', 'N/A')}\n"
            prompt += f"Beds: {comp.get('bedrooms', 'N/A')} | Baths: {comp.get('bathrooms', 'N/A')}\n"
            prompt += f"Sqft: {comp.get('square_feet', 'N/A')}\n"
            prompt += f"Distance: {comp.get('distance', 'N/A')} miles\n"

        prompt += "\nProvide a detailed comparison and fair market value assessment."

        return prompt
