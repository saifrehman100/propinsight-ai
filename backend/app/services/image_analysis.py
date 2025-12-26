"""Image analysis service using Gemini Vision."""

import logging
from app.llm.gemini_client import gemini_client
from app.llm.prompts import PromptTemplates

logger = logging.getLogger(__name__)


class ImageAnalysisService:
    """Service for analyzing property images."""

    async def analyze_image(
        self,
        image_url: str,
        property_context: str = ""
    ) -> dict:
        """Analyze property image."""
        try:
            prompt = PromptTemplates.image_analysis_prompt(property_context)
            analysis = await gemini_client.analyze_image(image_url, prompt)

            return {
                'analysis': analysis,
                'room_type': self._extract_room_type(analysis),
                'features': self._extract_features(analysis),
                'condition_score': self._estimate_condition(analysis)
            }
        except Exception as e:
            logger.error(f"Error analyzing image: {e}")
            raise

    def _extract_room_type(self, analysis: str) -> str:
        """Extract room type from analysis."""
        analysis_lower = analysis.lower()
        if 'kitchen' in analysis_lower:
            return 'kitchen'
        elif 'bedroom' in analysis_lower:
            return 'bedroom'
        elif 'bathroom' in analysis_lower:
            return 'bathroom'
        elif 'living' in analysis_lower:
            return 'living_room'
        return 'unknown'

    def _extract_features(self, analysis: str) -> list[str]:
        """Extract features from analysis."""
        features = []
        analysis_lower = analysis.lower()

        keywords = ['granite', 'hardwood', 'stainless steel', 'fireplace',
                   'high ceilings', 'natural light', 'updated', 'modern']

        for keyword in keywords:
            if keyword in analysis_lower:
                features.append(keyword)

        return features

    def _estimate_condition(self, analysis: str) -> float:
        """Estimate condition score from analysis."""
        analysis_lower = analysis.lower()
        score = 7.0  # Default

        positive_words = ['excellent', 'pristine', 'updated', 'modern', 'renovated']
        negative_words = ['dated', 'worn', 'damage', 'repair', 'old']

        for word in positive_words:
            if word in analysis_lower:
                score += 0.5
        for word in negative_words:
            if word in analysis_lower:
                score -= 0.5

        return min(10.0, max(1.0, score))


image_analysis_service = ImageAnalysisService()
