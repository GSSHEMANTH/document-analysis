import os
import json
import logging
from typing import Optional
from google import genai
from google.genai import types
from google.genai.errors import APIError

from .schemas import ClassificationResult
from .prompts import CLASSIFIER_SYSTEM_INSTRUCTION, CLASSIFIER_USER_PROMPT

logger = logging.getLogger(__name__)

class DocumentClassifier:
    """Classifies vendor documents using Gemini multimodal capabilities."""

    def __init__(self, api_key: Optional[str] = None):
        # Fallback to env variable if not provided
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY environment variable is missing.")
        
        # Initialize the modern google-genai Client
        self.client = genai.Client(api_key=self.api_key)

    def classify_document(self, file_bytes: bytes, mime_type: str) -> ClassificationResult:
        """
        Classifies a document from bytes.
        Supports PDF and image formats (PNG, JPEG, etc.).
        """
        try:
            # Create the part from bytes
            part = types.Part.from_bytes(
                data=file_bytes,
                mime_type=mime_type
            )

            # Request structured output from Gemini using Pydantic schema
            response = self.client.models.generate_content(
                model='gemini-3.6-flash',
                contents=[part, CLASSIFIER_USER_PROMPT],
                config=types.GenerateContentConfig(
                    system_instruction=CLASSIFIER_SYSTEM_INSTRUCTION,
                    response_mime_type="application/json",
                    response_schema=ClassificationResult,
                    temperature=0.0  # Set temperature to 0 for deterministic classification
                )
            )

            if not response.text:
                raise ValueError("Empty response received from Gemini model.")

            # Load the result into the Pydantic schema
            result = ClassificationResult.model_validate_json(response.text)
            return result

        except APIError as e:
            logger.error(f"Gemini API Error during classification: {e}")
            raise RuntimeError(f"Gemini API failure during classification: {str(e)}")
        except Exception as e:
            logger.error(f"Error classifying document: {e}")
            # Fallback classification if model output fails
            return ClassificationResult(
                document_type="unknown",
                confidence=0.0,
                reason=f"Classification failed with error: {str(e)}"
            )
