"""Google Gemini AI client."""

import logging
from typing import Optional, List, Dict, Any
import google.generativeai as genai
from google.generativeai import GenerativeModel
from google.generativeai.types import HarmCategory, HarmBlockThreshold

from app.config.settings import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class GeminiClient:
    """Client for Google Gemini AI interactions."""

    _instance: Optional['GeminiClient'] = None
    _initialized: bool = False

    # Model configurations
    MODELS = {
        'text': 'gemini-2.5-pro',
        'vision': 'gemini-2.5-pro',
        'flash': 'gemini-2.5-flash'
    }

    def __new__(cls):
        """Singleton pattern for Gemini client."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        """Initialize Gemini client."""
        if not self._initialized:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self._initialized = True
            logger.info("Gemini client initialized")

    def _get_model(self, model_type: str = 'text') -> GenerativeModel:
        """
        Get Gemini model instance.

        Args:
            model_type: Model type (text, vision, flash)

        Returns:
            GenerativeModel instance
        """
        model_name = self.MODELS.get(model_type, self.MODELS['text'])
        return genai.GenerativeModel(model_name)

    def _get_safety_settings(self) -> Dict[HarmCategory, HarmBlockThreshold]:
        """
        Get safety settings for content generation.

        Returns:
            Safety settings dictionary
        """
        return {
            HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
            HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
            HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
            HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
        }

    async def generate_text(
        self,
        prompt: str,
        system_instruction: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        model_type: str = 'text'
    ) -> str:
        """
        Generate text using Gemini.

        Args:
            prompt: User prompt
            system_instruction: System instruction for model behavior
            temperature: Sampling temperature (0.0-1.0)
            max_tokens: Maximum tokens to generate
            model_type: Model type to use

        Returns:
            Generated text
        """
        try:
            model = self._get_model(model_type)

            generation_config = {
                'temperature': temperature,
                'max_output_tokens': max_tokens,
            }

            # Build full prompt with system instruction
            full_prompt = prompt
            if system_instruction:
                full_prompt = f"{system_instruction}\n\n{prompt}"

            response = model.generate_content(
                full_prompt,
                generation_config=generation_config,
                safety_settings=self._get_safety_settings()
            )

            if response.text:
                return response.text
            else:
                logger.warning("No text in Gemini response")
                return ""

        except Exception as e:
            logger.error(f"Error generating text with Gemini: {e}")
            raise

    async def generate_chat_response(
        self,
        messages: List[Dict[str, str]],
        system_instruction: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048
    ) -> str:
        """
        Generate chat response using Gemini.

        Args:
            messages: List of message dicts with 'role' and 'content'
            system_instruction: System instruction
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate

        Returns:
            Generated response text
        """
        try:
            model = self._get_model('text')

            # Convert messages to Gemini format
            history = []
            for msg in messages[:-1]:  # All except last message
                role = 'user' if msg['role'] == 'user' else 'model'
                history.append({
                    'role': role,
                    'parts': [msg['content']]
                })

            # Start chat session
            chat = model.start_chat(history=history)

            generation_config = {
                'temperature': temperature,
                'max_output_tokens': max_tokens,
            }

            # Send last message
            last_message = messages[-1]['content']
            if system_instruction and len(messages) == 1:
                # Add system instruction to first message
                last_message = f"{system_instruction}\n\n{last_message}"

            response = chat.send_message(
                last_message,
                generation_config=generation_config,
                safety_settings=self._get_safety_settings()
            )

            return response.text if response.text else ""

        except Exception as e:
            logger.error(f"Error generating chat response: {e}")
            raise

    async def analyze_image(
        self,
        image_url: str,
        prompt: str,
        temperature: float = 0.4
    ) -> str:
        """
        Analyze an image using Gemini Vision.

        Args:
            image_url: URL of image to analyze
            prompt: Analysis prompt
            temperature: Sampling temperature

        Returns:
            Analysis text
        """
        try:
            model = self._get_model('vision')

            generation_config = {
                'temperature': temperature,
                'max_output_tokens': 1024,
            }

            # Create content with image and text
            response = model.generate_content(
                [prompt, {'mime_type': 'image/jpeg', 'data': image_url}],
                generation_config=generation_config,
                safety_settings=self._get_safety_settings()
            )

            return response.text if response.text else ""

        except Exception as e:
            logger.error(f"Error analyzing image: {e}")
            raise

    async def generate_structured_output(
        self,
        prompt: str,
        schema: Dict[str, Any],
        temperature: float = 0.3
    ) -> Dict[str, Any]:
        """
        Generate structured output matching a schema.

        Args:
            prompt: Generation prompt
            schema: JSON schema for output structure
            temperature: Sampling temperature

        Returns:
            Structured output dictionary
        """
        try:
            import json

            # Add schema to prompt
            schema_prompt = f"{prompt}\n\nProvide output in the following JSON format:\n{json.dumps(schema, indent=2)}"

            response_text = await self.generate_text(
                schema_prompt,
                temperature=temperature,
                model_type='text'
            )

            # Extract JSON from response
            # Try to find JSON in code blocks first
            if '```json' in response_text:
                json_start = response_text.find('```json') + 7
                json_end = response_text.find('```', json_start)
                json_text = response_text[json_start:json_end].strip()
            elif '```' in response_text:
                json_start = response_text.find('```') + 3
                json_end = response_text.find('```', json_start)
                json_text = response_text[json_start:json_end].strip()
            else:
                json_text = response_text

            # Parse JSON
            return json.loads(json_text)

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON from Gemini response: {e}")
            logger.debug(f"Response text: {response_text}")
            raise
        except Exception as e:
            logger.error(f"Error generating structured output: {e}")
            raise

    async def count_tokens(self, text: str) -> int:
        """
        Count tokens in text.

        Args:
            text: Text to count tokens for

        Returns:
            Token count
        """
        try:
            model = self._get_model('text')
            result = model.count_tokens(text)
            return result.total_tokens
        except Exception as e:
            logger.error(f"Error counting tokens: {e}")
            # Rough estimate: 1 token ≈ 4 characters
            return len(text) // 4


# Global instance
gemini_client = GeminiClient()
